# Adapting pipelines for vendor variants

This pack ships pipelines for 4 reference sources. Every client has slightly different field names. This doc shows the canonical adaptation pattern.

## The principle

Each pipeline has three sections:

1. **Parse** — extract fields from the vendor-specific raw format
2. **Rename to ECS** — `mutate { rename => { ... } }` to canonical ECS names
3. **Enrich + classify** — geoip, MITRE tagging, event.category

**Only section 1 and 2 change per vendor.** The dashboard never sees vendor-specific names.

## Example: Cisco ASA in place of Palo Alto

The Cisco ASA traffic log line looks like:

```
<166>%ASA-6-302013: Built outbound TCP connection 12345 for outside:8.8.8.8/53 (8.8.8.8/53) to inside:10.0.0.1/45678 (10.0.0.1/45678)
```

Replacement pipeline (drop in place of `40-paloalto.conf`):

```ruby
input { pipeline { address => "ciscoasa-traffic" } }

filter {
  grok {
    match => {
      "message" => "%%ASA-%{INT:[log][syslog][severity][code]}-%{INT:[event][code]}: Built %{WORD:flow_direction} %{WORD:[network][transport]} connection %{INT:[network][community_id]} for %{WORD:src_zone}:%{IP:[source][ip]}/%{INT:[source][port]} \(%{IP:[source][nat][ip]}/%{INT:[source][nat][port]}\) to %{WORD:dst_zone}:%{IP:[destination][ip]}/%{INT:[destination][port]}"
    }
  }

  mutate {
    add_field => {
      "[event][module]" => "cisco"
      "[event][dataset]" => "cisco.asa"
      "[observer][vendor]" => "Cisco"
      "[observer][product]" => "ASA"
      "[observer][type]" => "firewall"
      "[event][category]" => "network"
      "[event][type]" => "connection"
      "[event][outcome]" => "success"
    }
  }

  if [source][ip] {
    geoip { source => "[source][ip]" target => "[source][geo]" }
  }

  mutate {
    add_field => {
      "[data_stream][type]" => "logs"
      "[data_stream][dataset]" => "cisco.asa"
      "[data_stream][namespace]" => "default"
    }
  }
}

output { pipeline { send_to => "output-elasticsearch" } }
```

Then in `00-input.conf` change the routing key:

```ruby
} else if [type] == "syslog" and [message] =~ /%ASA/ {
  mutate { add_field => { "[log_source]" => "ciscoasa_traffic" } }
}
```

The dashboard will **automatically** show Cisco events in the World Map and Top Attackers panels because they query `source.ip` / `source.geo.country_iso_code`.

## Example: FortiGate

Forti emits key=value:

```
date=2026-05-18 time=03:42:11 devname="FW01" srcip=1.2.3.4 dstip=5.6.7.8 srcport=43123 dstport=443 proto=6 action=blocked
```

Use `kv` filter, then rename:

```ruby
filter {
  kv { source => "message" target => "fgt" }
  mutate {
    rename => {
      "[fgt][srcip]" => "[source][ip]"
      "[fgt][dstip]" => "[destination][ip]"
      "[fgt][srcport]" => "[source][port]"
      "[fgt][dstport]" => "[destination][port]"
    }
  }
}
```

## Example: AWS CloudTrail

CloudTrail records ship as JSON. The mapping is:

| CloudTrail field | ECS field |
|---|---|
| `eventTime` | `@timestamp` |
| `sourceIPAddress` | `source.ip` |
| `userIdentity.userName` | `user.name` |
| `userIdentity.arn` | `user.id` |
| `eventName` | `event.action` |
| `eventSource` | `cloud.service.name` |
| `awsRegion` | `cloud.region` |
| `errorCode` | implies `event.outcome:failure` |

Filebeat's `aws-cloudtrail` module already does this; if you're not using the module, ship raw JSON to Logstash and apply the renames above.

## Checklist for adding a new source

1. Create `logstash/pipeline/NN-<vendor>.conf` with a unique `pipeline.address`
2. Add it to `pipelines.yml`
3. Add a routing branch in `00-input.conf` setting `[log_source]`
4. Make sure these ECS fields are populated for the dashboard to light up:
   - `@timestamp`, `event.outcome`, `event.module`, `event.category`
   - `source.ip` + `source.geo.country_iso_code` (for map)
   - Optionally `threat.technique.id` (for MITRE table)
5. Restart Logstash, check `logs-<dataset>-default` index appears, then refresh the dashboard
