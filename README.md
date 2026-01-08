# Projet1Cyber

## Architecture du git

Ce Github est structuré de la manière suivante :

- README.md — ce fichier
- Fichiers Supplémentaires
- snort/  
  - README-install.md — installation & configuration de **Snort**  
  - local.rules — règles Snort (fichier à charger)  
- syslog-ng/  
  - README-install.md — installation & configuration de **syslog-ng**  
  - syslog-ng.conf — exemple de configuration (forward → Elasticsearch)  
- elastic-kibana/  
  - README-install.md — installation & configuration de **Elasticsearch** + **Kibana**  
  - dashboards/ — exports JSON des dashboards Kibana

## Installation de l'environnement linux

La machine utilisé pour les tests est une machine Kali Linux physique : [https://www.kali.org/get-kali/#kali-platforms](url).
Télécharge l'ISO Kali depuis la page officielle, puis crée une clé USB bootable (Rufus / balenaEtcher).
Démarre la machine sur la clé, lance l'installateur graphique ou en mode texte, choisis langue/partitionnement (GUID pour UEFI ou tout le disque), crée l'utilisateur et définis un mot de passe.
Après le premier démarrage, mets à jour le système (sudo apt update && sudo apt upgrade), installe les paquets nécessaires (ssh, curl, etc.)


## Installation et configuration de Snort
Rendez-vous dans le dossier snort pour suivre le guide d'installation présent ainsi que les fichiers supplémentaire à intégrer. 

## Installation et configuration d'elasticsearch + Kibana
Rendez-vous dans le dossier d'elasticsearch et Kibana pour suivre le guide d'installation présent ainsi que les fichiers supplémentaire à intégrer. 

## Installation et configuration de syslog-ng
Rendez-vous dans le dossier syslog-ng pour suivre le guide d'installation présent ainsi que les fichiers supplémentaire à intégrer.

## Création des liens entre Syslog-ng, Elastisearch/Kibana et Snort

Le liens entre ces trois composants ce fait en deux parties:

- 1)Le lien entre Syslog-ng et snort.
- 2)Le lien entre Syslog-ng et Elasticsearch/Kibana.


Pour ce faire, il suffit de télécharger le fichier snort.conf présent dans répository et de le déplacer dans /etc/Syslog-ng/conf.d/snort.conf. Ce fichier comprend des commentaires sous formes d'en-têtes permettant de comprendre ce que fait chaque partie

## Réalisation des scénarios

### Choix des scénarios et justifications

#### 1) Alerte DOS ICMP
Choisi parce que le flood ICMP est une méthode simple et fréquente pour tester la robustesse du réseau ; détecter des paquets ICMP massifs permet d’alerter tôt sur une attaque de déni de service réseau. Règle basique mais efficace.

#### 2) Alerte surcharge ICMP (payload > 800)
On cible ici les paquets anormalement gros (amplification ou fragmentation suspecte) qui ne sont pas du trafic commun. Cette régle est utile pour distinguer un ping normal d’un comportement anormal lié à des outils d’attaque ou des scans avancés.

#### 3) SSH sur port non standard
Beaucoup d’attaquants déplacent SSH sur des ports non standards pour contourner des règles basiques ; détecter la bannière SSH- sur un port inattendu permet d’identifier des connexions SSH hostiles ou mal configurées. Important pour repérer des tentatives de connexions.

Les deux régles suivantes sont considérées comme une seule :

#### 4) Scan TCP SYN rapide
En régle général, la reconnaissance est la première étape d’une attaque : un scan SYN multi-port en rafale indique reconnaissance active (nmap par exemple). La règle utilise un detection_filter pour réduire les faux positifs tout en gardant une sensibilité face aux scans rapides.

#### 5) Scan UDP
Les scans UDP sont souvent utilisés pour découvrir services non TCP (DNS, SNMP, etc.) et sont moins visibles ; cette régle permet de complèter la détection de reconnaissance réseau. Nécessaire pour couvrir les vecteurs non-TCP que Snort doit signaler.

Les deux régles suivantes sont considérées comme une seule :

#### 6) Injection SQL (UNION SELECT)
UNION SELECT est un pattern typique d’exploitation SQLi visant à exfiltrer colonnes/colonnes complémentaires ; le PCRE simple permet de capturer les tentatives basiques courantes. Prioritaire pour protéger les applis web internes et démontrer la corrélation logs/alerte.

#### 7) Injection SQL pattern ' OR 1=1
Pattern classique d’auth bypass et d’énumération via injection ; détecter ' OR 1=1 permet d’attraper les attaques simples et automatisées (bots, scanners). Complète la règle précédente en couvrant les payloads plus élémentaires mais encore très répandus.


### Tests des scénarios
Une vidéo (de notre création) explicative et de réalisation des tests est disponible sur ce lien youtube ou en racine du projet : [https://www.youtube.com/watch?v=dBB1p2jWnEc](url) 
Voici le procesus de test des scénarios:

**Lancer snort avec ces commandes:**
sudo pkill snort 2>/dev/null
sudo snort -c /etc/snort/snort.lua -i wlan0 -A alert_syslog

#### Scénario 1) DOS ICMP (sid:1000001)
 
*envois beaucoup d'ICMP depuis une autre machine vers une cible du HOME_NET*
ping -c 5 adr_ip_machine_victime

Attente : génération d’un grand volume d’ICMP.

Vérification : Fichier d’alerte Snort : sudo tail -n 50 /var/log/snort/alert → chercher sid:1000001 ou Alerte ! Suspicion DOS ICMP.

Kibana : index snort-*, recherche sid:1000001 ou msg:"Alerte ! Suspicion DOS ICMP".


#### Scénario 2) Surcharge ICMP (payload > 800) (sid:1000002)

*ping avec large payload*
ping -c 5 -s 1000 adr_ip_machine_victime

Attente : paquets ICMP de taille > 800 réceptionnés.

Vérification : presence de sid:1000002 / message payload > 800 dans /var/log/snort/alert ou Kibana.


#### Scénario 3) SSH sur port non standard (sid:1000003)
Lancer la commande suivant sur le terminal de la machine Elastic/snort:
nc -l -p 2222

Commande de test : depuis une autre machine :

*tentative de connexion SSH sur un port non standard (ex: 2222) sur la cible. $TARGET -> adresse de la machine*
printf "SSH- test\n" | nc $TARGET 2222

Attente : Snort voit la bannière SSH- sur port ≠ 22.

Vérification : chercher sid:1000003 ou Tentative de connexion SSH sur port non standard.


#### Scénario 4) Scan TCP SYN rapide (sid:1000004)

Commande de test :

sudo nmap -sS -p1-1024 --min-rate 1000 --max-retries 1 -Pn adr_ip_machine_victime

Attente : rafale de SYNs vers plusieurs ports.

Vérification : entrée sid:1000004 dans les alerts ; Kibana : timeline + top source IP.


#### Scénario 5) Scan UDP (sid:1000005)

Commande de test :

sudo nmap -sU -p1-1024 -Pn adr_ip_machine_victime

Attente : probes UDP multiples.

Vérification : sid:1000005 dans /var/log/snort/alert ou via Kibana.


#### Scénario 6) Injection SQL — UNION SELECT (sid:1000007)
Lancer la commande suivant sur le terminal de la machine Elastic/snort:
nc -l -p 80

Commande de test :

curl -s -o /dev/null "http://adr_ip_machine_victime/?q=1+union+select+1" || true

Attente : Snort inspecte l’URI et match le PCRE /union\s+select/i.

Vérification : sid:1000007 / Tentative d'injection SQL (UNION SELECT) visible dans les alerts ou Kibana.


#### Scénario 7) Injection SQL — ' OR 1=1 (sid:1000008)
Lancer la commande suivant sur le terminal de la machine Elastic/snort:
nc -l -p 80

Commande de test :

curl -s -o /dev/null "http://adr_ip_machine_victime/?q=1+or+1=1" || true

Attente : pattern ' OR 1=1 détecté.

Vérification : sid:1000008 dans les alertes et corrélation possible avec logs applicatifs.

Procédure de validation commune (après chaque test)


#### Consulter les logs Snort :

sudo tail -n 100 /var/log/snort/alert

Si syslog-ng → Elasticsearch : vérifier ingestion :

curl -k -u elastic:TON_MDP 'https://localhost:9200/snort-*/_search?q=sid:1000004&pretty'

Kibana : ouvrir l’index pattern snort-*, filtrer sur sid ou msg et prendre une capture d’écran (preuve).

Nettoyage : arrêter les outils d’attaque immédiatement (Ctrl-C) et vérifier l’impact sur la VM.

#BONUS

Nous avons réaliser trois bonus pour ce projet:

**Schéma réseau**

Nous avons réalisé un schéma réseau simple permettant de comprendre le processus et le context des tests d'attaques (Schéma Réseau Projet 1). 

**Envoies des alertes** 
Nous avons configuré l'envoie des alertes via SLACK. Cet outil, en production, peut être mis en place sur les ordinateurs des responsables sécurités ou sur un ecran de supervision avec par exemple Zabbix.
Tuto :
Le script alert_forwarder.py (en racine du git) permet d’envoyer automatiquement les alertes Snort reçues par syslog-ng vers un canal Slack via un webhook.
Installez-le dans /opt/alerting/, rendez-le exécutable, et définissez la variable d’environnement SLACK_WEBHOOK.
Ajoutez ensuite dans /etc/syslog-ng/syslog-ng.conf :

destination d_slack {
  program("/usr/bin/python3 /opt/alerting/alert_forwarder.py");
};
log { source(s_sys); filter(f_snort); destination(d_slack); };

Lancez Snort avec -A alert_syslog pour envoyer les alertes à syslog-ng : elles seront visibles dans Slack en temps réel (et peuvent aussi être indexées dans Elasticsearch/Kibana si configuré).

**Dashboard Kibana Personalisé**

Nous avons réalisé un Dashboard Kibana personalisé (visible dans la vidéo) qui affiche l'adresse IP source et de destination, le type d'alerte, la date et le count permettant d'analyser en directe les potenttielles attaques sur nos services.


# Conclusion

Ce projet montre la mise en place d'un système de détection et d'analyse des menaces via le biais de Snort, Syslog-ng et ElasticSearch/Kibana. Les différents scénarios d'attaques démontrent comment un système de supervision permet de détecter, centraliser et visualiser efficacement les alertes de sécurité. Ce système, même si il est adapté à un environnement de test, pose les bases d'une architecture de surveillance adaptable aux besoins d'un entreprise et robuste en fonction de ces besoins.
Une architecture système de ce type n'est qu'un début dans la réalisation d'un système de sécurité, qu'il est voué à subir des modifications et à travailler avec d'autres systèmes et logiciels tels que Zabbix, des pare-feux et bien d'autres. 
Ce projet nous as permit de mieux comprendre les enjeux d'une bonne mise en place d'outils cyber au sein d'entreprise et d'identifier les besoins de celle-ci. 
