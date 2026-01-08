# Install syslog-ng on Ubuntu or Debian

Les étapes d'installations suivantes sont valable pour Ubuntu 20.04 mais peuvent aussi être utilisées sur toute autre distribution supportée. Il suffit de changer les URLs

## 1. Download and install the release key:

    wget -qO - https://ose-repo.syslog-ng.com/apt/syslog-ng-ose-pub.asc | sudo apt-key add -

Ou, sur des distributions plus modernes:

    wget -qO - https://ose-repo.syslog-ng.com/apt/syslog-ng-ose-pub.asc | sudo gpg --dearmor -o /etc/apt/keyrings/syslog-ng-ose.gpg

## 2. Add the repository containing the latest stable build of syslog-ng to the APT sources. For example, on Ubuntu 20.04:

    echo "deb https://ose-repo.syslog-ng.com/apt/ stable ubuntu-focal" | sudo tee -a /etc/apt/sources.list.d/syslog-ng-ose.list

Ou, sur des distributions plus modernes comme Debian Trixie:

    echo "deb [signed-by=/etc/apt/keyrings/syslog-ng-ose.gpg] https://ose-repo.syslog-ng.com/apt/ stable <os>-<codename>[-<architecture>]" | sudo tee /etc/apt/sources.list.d/syslog-ng-ose.list > /dev/null

Lancez la commande suivante:

    apt-get update

## 3. Install syslog-ng and any of its subpackages:

    apt-get install syslog-ng-core syslog-ng-scl

Remarque : les paquets disponibles sur l’Open Build Service à l’adresse 

https://build.opensuse.org/project/show/home:laszlo_budai:syslog-ng

(qui étaient auparavant recommandés ici) ne sont plus maintenus.
Si vous utilisez ces paquets, il est conseillé de passer aux nouveaux dépôts. Commencez par suivre les instructions ci-dessous pour ajouter le nouveau dépôt, mettez ensuite à jour syslog-ng, puis supprimez l’ancien dépôt.
