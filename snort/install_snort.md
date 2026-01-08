# Installation et configuration de snort

## Installation de snort

 Installation de snort et de tous les paquets nécessaires

    apt install  snort -y 

## Configuration de snort

![image](../images/snort_config.png)

Verification de l’installation 

    snort -v

Configuration du process

    cd /etc/snort

Création d’une backup du fichier de conf

    sudo cp snort.conf snort.conf.default

Modification de la conf

    sudo nano snort.conf

Modification de la plage ip à surveiller

![image plage ip](../images/plage_ip.png) 

Test de la configuration (paramètre -T pour test, -i pour l’interface et -c pour le chemin de configuration à tester)

![image config](../images/test_config_snort.png) 

![image config output](../images/test_config_snort_output.png) 

Configuration des règles

![image config rules](../images/rules_config.png) 

## Connexion snort → syslog-ng

### snort version 2

Accédez au fichier snort.conf, souvent dans etc/snort/snort.conf

Décommentez la ligne :

    output alert_syslog: LOG_AUTH LOG_ALERT

### snort version 3

Accédez au fichier snort.lua, souvent dans etc/snort/snort.lua

Décommentez la ligne :

    --alert_syslog = {}

Pour obtenir ces lignes :

    alert_syslog = {
        facility = 'LOG_AUTH',
        priority = 'LOG_ALERT'
    }


Le fichier snort.lua et local.rules sont disponibles dans ce dossier et doivent être utiliser pour suivre la suite du projet.
Le HOME-NET présent dans le fichier local.rules est l'adresse ip du réseau de l'ordinateur, il suffit de faire un ip a, puis de récupérer l'adresse réseau ainsi que son masque. 
