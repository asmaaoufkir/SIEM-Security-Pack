# MITRE ATT&CK Coverage

The pipelines auto-tag events with MITRE ATT&CK technique IDs. The dashboard's **MITRE ATT&CK Techniques Observed** panel groups events by tactic → technique → count.

## Techniques tagged by this pack

| Tactic | Technique ID | Technique | Detection source |
|---|---|---|---|
| Initial Access (TA0001) | T1190 | Exploit Public-Facing Application | Nginx pipeline: SQLi/XSS in URL query; Palo Alto pipeline: vulnerability subtype |
| Execution (TA0002) | T1059 | Command and Scripting Interpreter | Windows event 4688 (process created) |
| Execution (TA0002) | T1059.001 | PowerShell | Windows 4688 + powershell.exe + suspicious flags (-enc, IEX, DownloadString...) |
| Execution (TA0002) | T1059.007 | JavaScript | Nginx pipeline: `<script>` / `javascript:` in URL |
| Persistence (TA0003) | T1136 | Create Account | Windows event 4720 |
| Lateral Movement (TA0008) | T1078 | Valid Accounts | Windows event 4648 (explicit-credentials logon) |
| Credential Access (TA0006) | T1110 | Brute Force | Failed SSH (auth.log) + Windows 4625 |
| Discovery (TA0007) | T1083 | File and Directory Discovery | Nginx pipeline: path traversal `../` patterns |
| Command and Control (TA0011) | T1071 | Application Layer Protocol | Palo Alto: spyware subtype |

## Extending coverage

Add tags in the relevant pipeline. For example, to flag `T1098 Account Manipulation` on Windows event 4738 (user account changed):

```ruby
} else if [winlog][event_id] == "4738" {
  mutate {
    add_field => {
      "[event][category]" => "iam"
      "[event][action]" => "user-modified"
      "[threat][technique][id]" => "T1098"
      "[threat][technique][name]" => "Account Manipulation"
      "[threat][tactic][id]" => "TA0003"
      "[threat][tactic][name]" => "Persistence"
    }
  }
}
```

The dashboard picks it up automatically — the MITRE table queries `threat.tactic.name` and `threat.technique.id` as terms aggs.

## What's NOT covered

This pack focuses on the most common SOC detections. It does **not** include:

- Sigma rule engine integration (use Elastic Detection Rules instead)
- Watchers / detection rule alerts (separate purchase, see roadmap)
- Endpoint EDR telemetry (would require Sysmon or Elastic Defend)

If a client needs Sigma rules or detection rule alerts, they're a separate engagement built on top of this pack — but the ECS normalization is the prerequisite, and that's what we deliver here.
