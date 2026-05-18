# SOP - SIEM Security Pack

## Version
1.0

## Date
2026-05-18

## Auteur
Claude Code (Anthropic)

---

## 1. Introduction

### 1.1. Objectif
Ce SOP (Standard Operating Procedure) décrit les procédures standard pour l'installation, la configuration, la surveillance, la maintenance et la gestion des incidents du SIEM Security Pack.

### 1.2. Champ d'application
Ce document s'applique à tous les administrateurs système, ingénieurs sécurité et personnel technique travaillant avec le SIEM Security Pack.

### 1.3. Documentation associée
- [INSTALLATION.md](INSTALLATION.md) - Installation complète avec dépannage
- [ECS_MAPPING.md](ECS_MAPPING.md) - Mapping des champs ECS
- [SOURCES.md](SOURCES.md) - Adaptation des pipelines pour différents fournisseurs
- [MITRE_COVERAGE.md](MITRE_COVERAGE.md) - Couverture des techniques MITRE ATT&CK

---

## 2. Installation et Déploiement

### 2.1. Prérequis
- Docker 24.x avec Compose v2
- 4 Gio de RAM minimum
- Linux / macOS / Windows avec WSL2

### 2.2. Configuration initiale

#### 2.2.1. Copie du fichier de configuration
```bash
cp .env.example .env
```

#### 2.2.2. Édition des mots de passe (pour la production)
Éditer le fichier `.env` et modifier :
- `ELASTIC_PASSWORD`
- `PASSWORD` (pour Kibana)

### 2.3. Démarrage de la stack

#### 2.3.1. Démarrage complet
```bash
make up
```

#### 2.3.2. Vérification de l'état
```bash
make health
```

#### 2.3.3. Ouverture de Kibana
- URL: `https://localhost:5601`
- Accepter le certificat auto-signé
- Connexion: elastic / (mot de passe depuis `ELASTIC_PASSWORD`)

### 2.4. Temps de démarrage
Laisser 3 minutes pour le démarrage complet et le seeding des données historiques.

---

## 3. Configuration

### 3.1. Fichier .env
Le fichier `.env` contient toutes les variables d'environnement :
- `ELASTICSEARCH_PASSWORD` - Mot de passe elastic
- `ELASTICSEARCH_CERTIFICATE_PASSWORD` - Mot de passe du certificat
- `KIBANA_PASSWORD` - Mot de passe Kibana
- `LOGSTASH_PASSWORD` - Mot de passe Logstash

### 3.2. Configuration TLS
La stack utilise des certificats auto-signés générés au démarrage. Pour la production, remplacer par des certificats valides.

### 3.3. Configuration des pipelines Logstash
Les pipelines sont dans `logstash/pipeline/` :
- `00-input.conf` - Entrées générales
- `10-auth-ssh.conf` - Authentification SSH
- `20-nginx-access.conf` - Accès Nginx
- `30-windows-events.conf` - Événements Windows
- `40-paloalto.conf` - Firewall Palo Alto
- `99-output.conf` - Sortie Elasticsearch

### 3.4. Personnalisation pour un client
Pour adapter le SIEM à un client spécifique :
1. Identifier les sources de logs
2. Modifier les pipelines Logstash selon `SOURCES.md`
3. Tester avec les logs réels du client

---

## 4. Surveillance

### 4.1. Tableau de bord (Dashboard)
- Ouvrir Kibana → Dashboard → "SIEM Overview - Security Pack"
- Surveiller les KPI:
  - Failed Auth (Total)
  - Unique Attacker IPs
  - Failed Authentications Timeline
  - World Map - Attack Origins

### 4.2. Health check
```bash
make health
```

### 4.3. Logs en temps réel
```bash
make logs
```

### 4.4. Surveillance des conteneurs
```bash
docker-compose ps
docker-compose logs -f [service]
```

### 4.5. Performance Elasticsearch
- Surveiller l'utilisation du disque
- Vérifier les temps de réponse des requêtes
- Surveiller les indices (`logs-*-default`)

---

## 5. Maintenance

### 5.1. Redémarrage des services

#### 5.1.1. Redémarrer tout
```bash
make down
make up
```

#### 5.1.2. Redémarrer un service spécifique
```bash
docker-compose restart logstash
docker-compose restart elasticsearch
docker-compose restart kibana
```

### 5.2. Gestion des données

#### 5.2.1. Réinitialiser les données (supprime tout historique)
```bash
make clean
make up
```

#### 5.2.2. Re-sélectionner les données historiques
```bash
make seed
```

#### 5.2.3. Redémarrer le flux en direct
```bash
make stream
```

### 5.3. Mises à jour

#### 5.3.1. Mise à jour de la stack Docker
1. `git pull` pour obtenir la dernière version
2. `make down`
3. `make up` (les images seront re-téléchargées si nécessaire)

#### 5.3.2. Mise à jour des pipelines Logstash
1. Modifier les fichiers dans `logstash/pipeline/`
2. Redémarrer Logstash: `docker-compose restart logstash`
3. Vérifier les logs pour les erreurs de syntaxe

### 5.4. Sauvegardes

#### 5.4.1. Sauvegarde des données Elasticsearch
```bash
# Créer un snapshot repository
curl -X PUT "localhost:9200/_snapshot/my_backup" \
  -H 'Content-Type: application/json' \
  -d'{"type": "fs", "settings": {"location": "/backup/path"}}'

# Prendre un snapshot
curl -X PUT "localhost:9200/_snapshot/my_backup/snapshot_1" \
  -H 'Content-Type: application/json' \
  -d'{"indices": "logs-*", "ignore_unavailable": false, "include_global_state": false}'
```

#### 5.4.2. Sauvegarde des configurations
- Sauvegarder régulièrement:
  - `docker-compose.yml`
  - `logstash/pipeline/` (tous les fichiers)
  - `kibana/dashboards/` (tous les dashboards)
  - `.env` (sans les mots de passe en clair)

---

## 6. Gestion des Incidents de Sécurité

### 6.1. Détection d'incidents

#### 6.1.1. Indicateurs clés
- Pics soudains d'échecs d'authentification
- Attaques provenant de nouveaux pays
- Activités anormales à des heures inhabituelles
- Détections MITRE ATT&CK activées

#### 6.1.2. Alertes automatisées
Configurer des alertes dans Kibana:
- Échecs d'authentification > seuil
- Attaques depuis des pays spécifiques
- Activation de techniques MITRE spécifiques

### 6.2. Investigation

#### 6.2.1. Analyse des logs
1. Identifier la source de l'attaque
2. Analyser le type d'attaque
3. Vérifier si c'est une fausse alerte

#### 6.2.2. Requêtes d'investigation
```json
# Attaques par IP
GET logs-*/_search
{
  "query": {
    "bool": {
      "must": [
        {"term": {"event.outcome": "failure"}},
        {"range": {"@timestamp": {"gte": "now-1h"}}}
      ]
    }
  },
  "aggs": {
    "top_attackers": {
      "terms": {"field": "source.ip", "size": 10}
    }
  }
}

# Techniques MITRE activées
GET logs-*/_search
{
  "query": {
    "bool": {
      "must": [
        {"exists": {"field": "threat.technique.id"}}
      ]
    }
  }
}
```

### 6.3. Containment et Remédiation

#### 6.3.1. Actions immédiates
1. Isoler les systèmes affectés
2. Bloquer les IPs malveillantes au firewall
3. Changer les mots de passe compromis

#### 6.3.2. Documentation
- Enregistrer toutes les actions prises
- Mettre à jour les journaux d'investigation
- Rédiger un rapport post-incident

---

## 7. Dépannage

### 7.1. Problèmes courants

#### 7.1.1. Kibana ne se charge pas
- Vérifier le health check: `make health`
- Vérifier les logs: `make logs`
- Vérifier les mots de passe dans `.env`

#### 7.1.2. Pas de données dans le dashboard
- Vérifier que les pipelines Logstash fonctionnent
- Vérifier les connexions Elasticsearch
- Vérifier les mappings ECS

#### 7.1.3. Mémoire insuffisante
- Augmenter la RAM allouée à Docker
- Réduire le nombre de pipelines actifs
- Optimiser les requêtes Elasticsearch

### 7.2. Logs d'erreur

#### 7.2.1. Logstash
```bash
docker-compose logs logstash
```

#### 7.2.2. Elasticsearch
```bash
docker-compose logs elasticsearch
```

#### 7.2.3. Kibana
```bash
docker-compose logs kibana
```

### 7.3. Ressources utiles
- Documentation Elastic: https://www.elastic.co/guide/
- Stack Overflow: https://stackoverflow.com/questions/tagged/elasticstack
- GitHub Issues: https://github.com/elastic/elastic-stack-issues

---

## 8. Sécurité

### 8.1. Meilleures pratiques

#### 8.1.1. Mots de passe
- Utiliser des mots de passe forts et uniques
- Changer les mots de passe régulièrement
- Ne pas stocker les mots de passe en clair

#### 8.1.2. Accès réseau
- Restreindre l'accès à Kibana par IP
- Utiliser un VPN pour l'accès distant
- Désactiver les ports inutiles

#### 8.1.3. Mises à jour de sécurité
- Maintenir Docker à jour
- Mettre à jour Elastic Stack régulièrement
- Appliquer les correctifs de sécurité promptement

### 8.2. Audit

#### 8.2.1. Logs d'accès
Surveiller les accès à Kibana et Elasticsearch :
```json
# Accès à Kibana
GET kibana_sample_data_logs-*/_search
{
  "query": {
    "bool": {
      "must": [
        {"term": {"kubernetes.namespace": "kibana"}}
      ]
    }
  }
}
```

#### 8.2.2. Rapports d'audit
Générer des rapports mensuels d'activité :
- Connexions réussies/échouées
- Modifications de configurations
- Accès aux données sensibles

---

## 9. Personnalisation pour Clients

### 9.1. Processus de personnalisation

#### 9.1.1. Évaluation des besoins
1. Identifier les sources de logs du client
2. Déterminer les KPI importants
3. Évaluer les exigences de sécurité

#### 9.1.2. Adaptation des pipelines
1. Modifier les pipelines Logstash existants
2. Ajouter de nouveaux parsers si nécessaire
3. Tester avec des données réelles

#### 9.1.3. Création de dashboards personnalisés
1. Exporter les dashboards existants
2. Modifier selon les besoins du client
3. Importer dans Kibana

### 9.2. Livrables

#### 9.2.1. Documentation spécifique
- Guide d'installation spécifique au client
- Configuration des pipelines adaptés
- Documentation des KPI métier

#### 9.2.2. Support et formation
- Formation des administrateurs
- Support pendant la période de garantie
- Documentation de troubleshooting

---

## 10. Annexes

### 10.1. Commandes Make utiles
```bash
make up                  # Démarrer la stack
make down                # Arrêter la stack
make logs                # Afficher les logs
make health              # Vérifier la santé
make import-dashboards   # Réimporter les dashboards
make seed                # Re-sélectionner les données historiques
make stream              # Redémarrer le flux en direct
make clean               # Supprimer les volumes (données perdues)
make reset               # clean + up
```

### 10.2. Structure des fichiers
```
SIEM Security Pack/
├── docker-compose.yml         # Configuration Docker complète
├── .env.example              # Exemple de fichier de variables d'environnement
├── Makefile                  # Commandes utiles
├── logstash/
│   ├── config/
│   │   ├── logstash.yml      # Configuration Logstash
│   │   └── pipelines.yml     # Déclaration des pipelines
│   └── pipeline/             # Fichiers de configuration des pipelines
│       ├── 00-input.conf
│       ├── 10-auth-ssh.conf
│       ├── 20-nginx-access.conf
│       ├── 30-windows-events.conf
│       ├── 40-paloalto.conf
│       └── 99-output.conf
├── kibana/
│   ├── config/
│   │   └── kibana.yml        # Configuration Kibana
│   └── dashboards/
│       └── siem-overview.ndjson # Dashboard prêt à l'emploi
├── generator/                # Générateur d'événements de sécurité
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       ├── __init__.py
│       ├── events.py         # Factories d'événements ECS
│       ├── main.py           # Point d'entrée
│       ├── scenarios.py      # Scénarios d'attaque
│       ├── seed_history.py   # Génération d'historique
│       └── threat_ips.py     # IP par pays pour authenticité
├── scripts/
│   ├── import-dashboards.sh  # Script d'import des dashboards
│   ├── health-check.sh       # Script de vérification de santé
│   └── reset-passwords.sh    # Script de réinitialisation des mots de passe
└── Docs/                     # Documentation complète
    ├── INSTALLATION.md
    ├── ECS_MAPPING.md
    ├── SOURCES.md
    ├── MITRE_COVERAGE.md
    └── SOP.md                # Ce document
```

### 10.3. Glossaire
- **ECS**: Elastic Common Schema - Schéma commun Elastic
- **SIEM**: Security Information and Event Management
- **KPI**: Key Performance Indicator
- **MITRE ATT&CK**: Cadre de référence pour les techniques d'attaque
- **TLS**: Transport Layer Security

---

## 11. Révision et Approbation

### 11.1. Historique des révisions
| Version | Date       | Auteur            | Changements                          |
|---------|------------|-------------------|-------------------------------------|
| 1.0     | 2026-05-18 | Claude Code      | Création initiale                   |

### 11.2. Approbations
| Rôle                  | Nom               | Date       | Signature |
|-----------------------|-------------------|------------|-----------|

---

## 12. Contacts

### 12.1. Support technique
- Email: support@siemsecuritypack.com
- Téléphone: +33 1 23 45 67 89
- Horaires: 24/7

### 12.2. Commercial
- Email: sales@siemsecuritypack.com
- Téléphone: +33 1 23 45 67 88

---

*Ce document est la propriété exclusive de SIEM Security Pack. Toute reproduction ou distribution sans autorisation est interdite.*