# INSTALLATION ET CONFIGURATION D’ELASTICSEARCH, SYSLOG-NG ET KIBANA

## 1. PRÉ-REQUIS
Mettre à jour le système et installer Java :
    sudo apt update && sudo apt upgrade -y
    sudo apt install openjdk-17-jdk -y

## 2. INSTALLATION D’ELASTICSEARCH
Ajouter la clé et le dépôt officiel :

    wget -qO - https://artifacts.elastic.co/GPG-KEY-elasticsearch | sudo gpg --dearmor -o /usr/share/keyrings/elasticsearch.gpg

    echo "deb [signed-by=/usr/share/keyrings/elasticsearch.gpg] https://artifacts.elastic.co/packages/8.x/apt stable main" |       sudo tee /etc/apt/sources.list.d/elastic-8.x.list

Installer Elasticsearch :

    sudo apt update
    sudo apt install elasticsearch -y

IMPORTANT !! : Mot de passe a trouver et a sauvegarder dans la commande précédente.

## 3. CONNEXION SYSLOG-NG → ELASTICSEARCH
Créer un fichier de configuration, remplacer password("TON_MDP") avec la bonnne valeur :

    sudo tee /etc/syslog-ng/conf.d/30-elasticsearch.conf > /dev/null <<'EOF'
    # Envoi des logs vers Elasticsearch via HTTP
    destination d_elasticsearch {
        http(
            url("https://localhost:9200/logs/_doc/")
            headers("Content-Type: application/json")
            method("POST")
            user("elastic")
            password("TON_MDP")
            tls(peer-verify(no))
            body("$(format-json --scope rfc5424 --scope nv-pairs --exclude DATE --key ISODATE)\n")
        );
    };

    log {
        source(s_src);
        destination(d_elasticsearch);
    };
    EOF

Vérifier la syntaxe :

    sudo syslog-ng --syntax-only -f /etc/syslog-ng/syslog-ng.conf && echo "syntax ok" || sudo journalctl -u syslog-ng -n 200 --no-pager

Redémarrer Syslog-ng :

    sudo systemctl restart syslog-ng
    sudo systemctl status syslog-ng --no-pager -l

## 4. INSTALLATION DE KIBANA
Installer Kibana :

    sudo apt update
    sudo apt install -y kibana

Activer et démarrer Kibana :

    sudo systemctl daemon-reload
    sudo systemctl enable --now kibana

Vérifier le statut :

    sudo systemctl status kibana --no-pager -l

Tester l’accès local :

    curl -k http://localhost:5601

## 5. CONNEXION KIBANA ↔ ELASTICSEARCH
Générer un token pour Kibana :

    sudo /usr/share/elasticsearch/bin/elasticsearch-create-enrollment-token -s kibana

Récupérer la clé de vérification dans les logs :

    sudo journalctl -u kibana.service -f
