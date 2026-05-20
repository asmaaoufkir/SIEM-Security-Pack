❯ 2026-05-18T17:53:07,296][ERROR][logstash.javapipeline    ][auth-ssh] Pipeline error {:pipeline_id=>"auth-ssh",                  
  :exception=>#<Java::JavaLang::IllegalArgumentException: illegal field value country_iso_code. valid values are                  
  [AUTONOMOUS_SYSTEM_NUMBER, AUTONOMOUS_SYSTEM_ORGANIZATION, CITY_NAME, COUNTRY_NAME, CONTINENT_CODE, CONTINENT_NAME,             
  COUNTRY_CODE2, COUNTRY_CODE3, DOMAIN, IP, ISP, POSTAL_CODE, DMA_CODE, REGION_NAME, REGION_CODE, REGION_ISO_CODE, TIMEZONE,      
  LOCATION, LATITUDE, LONGITUDE, ORGANIZATION, NETWORK, HOSTING_PROVIDER, TOR_EXIT_NODE, ANONYMOUS_VPN, ANONYMOUS, PUBLIC_PROXY,  
  RESIDENTIAL_PROXY]>, :backtrace=>["org.logstash.filters.geoip.Field.parseField(org/logstash/filters/geoip/Field.java:98)",      
  "java.util.stream.ReferencePipeline$3$1.accept(java/util/stream/ReferencePipeline.java:197)",                                   
  "java.util.AbstractList$RandomAccessSpliterator.forEachRemaining(java/util/AbstractList.java:722)",                             
  "java.util.stream.AbstractPipeline.copyInto(java/util/stream/AbstractPipeline.java:509)",                                       
  "java.util.stream.AbstractPipeline.wrapAndCopyInto(java/util/stream/AbstractPipeline.java:499)",                                
  "java.util.stream.ReduceOps$ReduceOp.evaluateSequential(java/util/stream/ReduceOps.java:921)",                                  
  "java.util.stream.AbstractPipeline.evaluate(java/util/stream/AbstractPipeline.java:234)",                                       
  "java.util.stream.ReferencePipeline.collect(java/util/stream/ReferencePipeline.java:682)",                                      
  "org.logstash.filters.geoip.GeoIPFilter.createDesiredFields(org/logstash/filters/geoip/GeoIPFilter.java:115)",                  
  "org.logstash.filters.geoip.GeoIPFilter.<init>(org/logstash/filters/geoip/GeoIPFilter.java:85)", "jdk.internal.reflect.DirectCo 
  nstructorHandleAccessor.newInstance(jdk/internal/reflect/DirectConstructorHandleAccessor.java:62)",                             
  "java.lang.reflect.Constructor.newInstanceWithCaller(java/lang/reflect/Constructor.java:502)",                                  
  "java.lang.reflect.Constructor.newInstance(java/lang/reflect/Constructor.java:486)",                                            
  "org.jruby.javasupport.JavaConstructor.newInstanceDirect(org/jruby/javasupport/JavaConstructor.java:133)",                      
  "org.jruby.RubyClass.new(org/jruby/RubyClass.java:949)",                                                                        
  "org.jruby.RubyClass$INVOKER$i$newInstance.call(org/jruby/RubyClass$INVOKER$i$newInstance.gen)", "RUBY.setup_filter(/usr/share/ 
  logstash/vendor/bundle/jruby/3.1.0/gems/logstash-filter-geoip-7.3.0-java/lib/logstash/filters/geoip.rb:152)", "RUBY.register(/u 
  sr/share/logstash/vendor/bundle/jruby/3.1.0/gems/logstash-filter-geoip-7.3.0-java/lib/logstash/filters/geoip.rb:109)",          
  "org.jruby.RubyClass.finvoke(org/jruby/RubyClass.java:598)", "org.jruby.RubyB                                                   
  ──── (21 lines hidden) ──────────────────────────────────────────────────────────────────────────────────────────────────────── 
  WithCaller(java/lang/reflect/Constructor.java:502)",                                                                            
  "java.lang.reflect.Constructor.newInstance(java/lang/reflect/Constructor.java:486)",                                            
  "org.jruby.javasupport.JavaConstructor.newInstanceDirect(org/jruby/javasupport/JavaConstructor.java:133)",                      
  "org.jruby.RubyClass.new(org/jruby/RubyClass.java:949)",                                                                        
  "org.jruby.RubyClass$INVOKER$i$newInstance.call(org/jruby/RubyClass$INVOKER$i$newInstance.gen)", "RUBY.setup_filter(/usr/share/ 
  logstash/vendor/bundle/jruby/3.1.0/gems/logstash-filter-geoip-7.3.0-java/lib/logstash/filters/geoip.rb:152)", "RUBY.register(/u 
  sr/share/logstash/vendor/bundle/jruby/3.1.0/gems/logstash-filter-geoip-7.3.0-java/lib/logstash/filters/geoip.rb:109)",          
  "org.jruby.RubyClass.finvoke(org/jruby/RubyClass.java:598)",                                                                    
  "org.jruby.RubyBasicObject.callMethod(org/jruby/RubyBasicObject.java:349)",                                                     
  "org.logstash.config.ir.compiler.FilterDelegatorExt.doRegister(org/logstash/config/ir/compiler/FilterDelegatorExt.java:89)",    
  "org.logstash.config.ir.compiler.AbstractFilterDelegatorExt.register(org/logstash/config/ir/compiler/AbstractFilterDelegatorExt 
  .java:75)", "org.logstash.config.ir.compiler.AbstractFilterDelegatorExt$INVOKER$i$0$0$register.call(org/logstash/config/ir/comp 
  iler/AbstractFilterDelegatorExt$INVOKER$i$0$0$register.gen)",                                                                   
  "RUBY.register_plugins(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:237)",                                   
  "org.jruby.RubyArray.each(org/jruby/RubyArray.java:1981)",                                                                      
  "org.jruby.RubyArray$INVOKER$i$0$0$each.call(org/jruby/RubyArray$INVOKER$i$0$0$each.gen)",                                      
  "RUBY.register_plugins(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:236)",                                   
  "RUBY.maybe_setup_out_plugins(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:617)",                            
  "RUBY.start_workers(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:249)",                                      
  "RUBY.run(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:194)",                                                
  "RUBY.start(/usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:146)",                                              
  "org.jruby.RubyProc.call(org/jruby/RubyProc.java:354)", "java.lang.Thread.run(java/lang/Thread.java:1583)"],                    
  "pipeline.sources"=>["/usr/share/logstash/pipeline/10-auth-ssh.conf"], :thread=>"#<Thread:0x6791dbda                            
  /usr/share/logstash/logstash-core/lib/logstash/java_pipeline.rb:134 run>"}                                                      
  [2026-05-18T17:53:07,303][ERROR][logstash.agent           ] Failed to execute action {:id=>:"auth-ssh",                         
  :action_type=>LogStash::ConvergeResult::FailedAction, :message=>"Could not execute action: PipelineAction::Create<auth-ssh>,    
  action_result: false", :backtrace=>nil}                                                                                         

● Je vois qu'il y a des erreurs dans les logs Logstash. Analysons-les :

  1. Erreur principale : illegal field value country_iso_code. valid values are [...] - Cela indique que le champ country_iso_code
   n'est pas reconnu par le plugin GeoIP. Le problème vient du fait que dans la version 8.x d'Elastic, le plugin GeoIP attend des
  noms de champs différents.
  2. Erreur de configuration Elasticsearch : Invalid setting for elasticsearch output plugin - Il y a un problème de configuration
   dans le pipeline de sortie.

  Regardons le fichier 99-output.conf pour voir ce qui ne va pas :

  Read 1 file (ctrl+o to expand)

● Le problème est que dans Logstash 8.x, les paramètres data_stream, data_stream_type, data_stream_dataset, data_stream_namespace
  ont été remplacés par data_stream avec des paramètres différents. Il faut utiliser data_stream avec dataset et namespace comme
  paramètres.
 
  Regardons la documentation Logstash 8.x. Le format correct est :
  elasticsearch {
    hosts => ...
    user => ...
    password => ...
    ssl_enabled => true
    ssl_certificate_authorities => ...

    data_stream => {
      dataset => "%{[data_stream][dataset]}"
      namespace => "%{[data_stream][namespace]}"
    }

    retry_on_conflict => 3
    action => "create"
  }

  Modifions le fichier 99-output.conf :

● Update(logstash\pipeline\99-output.conf)

──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 Edit file
 logstash\pipeline\99-output.conf
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
 19      ssl_certificate_authorities => "/usr/share/logstash/certs/ca/ca.crt"
 20  
 21      # Data stream routing (ECS native)
 22 -    data_stream => "true"                                                                                                    
 23 -    data_stream_type => "logs"                                                                                               
 24 -    data_stream_dataset => "%{[data_stream][dataset]}"                                                                       

    retry_on_conflict => 3
    action => "create"
  }

  Modifions le fichier 99-output.conf :

● Update(logstash\pipeline\99-output.conf)
  ⎿  Added 4 lines, removed 4 lines
      19      ssl_certificate_authorities => "/usr/share/logstash/certs/ca/ca.crt"
      20  
      21      # Data stream routing (ECS native)
      22 -    data_stream => "true"                                                                                        
      23 -    data_stream_type => "logs"                                                                                   
      24 -    data_stream_dataset => "%{[data_stream][dataset]}"                                                           
      25 -    data_stream_namespace => "%{[data_stream][namespace]}"                                                       
      22 +    data_stream => {                                                                                             
      23 +      dataset => "%{[data_stream][dataset]}"                                                                     
      24 +      namespace => "%{[data_stream][namespace]}"                                                                 
      25 +    }                                                                                                            
      26  
      27      # Resiliency
      28      retry_on_conflict => 3

● Maintenant, regardons les erreurs GeoIP. Le problème est que dans Logstash 8.x, le plugin GeoIP attend des noms de champs
  différents. Au lieu de source.geo.country_iso_code, il faut utiliser source.geo.country_code2 ou source.geo.country_code3.

  Modifions les pipelines pour utiliser les bons noms de champs.

  Regardons d'abord le pipeline 10-auth-ssh.conf :

  Read 1 file (ctrl+o to expand)

● Le problème est que le plugin GeoIP dans Logstash 8.x attend des noms de champs différents. Au lieu de country_iso_code, il faut
   utiliser country_code2 ou country_code3.

  Modifions la ligne 69 pour utiliser country_code2 :

● Update(logstash\pipeline\10-auth-ssh.conf)
  ⎿  Error editing file

● Je dois copier la chaîne exacte depuis le fichier. Regardons de plus près :

  Searched for 1 pattern, read 1 file (ctrl+o to expand)

● Je vais lire le fichier ligne par ligne pour voir exactement ce qui est écrit.

  Read 1 file (ctrl+o to expand)

● Je vois le problème. La chaîne exacte est :
  geoip {
    source => "[source][ip]"
    target => "[source][geo]"
    fields => ["city_name", "country_name", "country_iso_code", "continent_code", "location", "region_name", "timezone"]
  }

  Mais quand je l'ai copiée, j'ai oublié les espaces. Essayons avec les espaces corrects :

● Update(logstash\pipeline\10-auth-ssh.conf)

──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
 Edit file
 logstash\pipeline\10-auth-ssh.conf
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
    source => "[source][ip]"
    target => "[source][geo]"
    fields => ["city_name", "country_name", "country_iso_code", "continent_code", "location", "region_name", "timezone"]
  }

  Mais quand je l'ai copiée, j'ai oublié les espaces. Essayons avec les espaces corrects :

● Update(logstash\pipeline\10-auth-ssh.conf)
  ⎿  Added 1 line, removed 1 line
      66      geoip {
      67        source => "[source][ip]"
      68        target => "[source][geo]"
      69 -      fields => ["city_name", "country_name", "country_iso_code", "continent_code", "location", "region_name", "t
         -imezone"]                                                                                                        
      69 +      fields => ["city_name", "country_name", "country_code2", "continent_code", "location", "region_name", "time
         +zone"]                                                                                                           
      70      }
      71  
      72      # ASN lookup adds source.as.organization.name (which ISP/hoster)

● Maintenant, faisons de même pour les autres pipelines. Regardons d'abord le pipeline 20-nginx-access.conf :

  Read 1 file (ctrl+o to expand)

● Regardons la partie GeoIP du pipeline 20-nginx-access.conf :

  Read 1 file (ctrl+o to expand)