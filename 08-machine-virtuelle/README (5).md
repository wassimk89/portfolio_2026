# 08 – Machine virtuelle Linux sur Azure avec PowerShell

## Objectif

Créer une machine virtuelle **Ubuntu 22.04 LTS** sur Microsoft Azure en ligne de commande, avec PowerShell (module `Az`), une clé SSH et un groupe de sécurité réseau (NSG), puis vérifier qu'elle fonctionne en s'y connectant en SSH.

## Technologies

Microsoft Azure, PowerShell (module `Az`), SSH, Ubuntu Server 22.04 LTS.

## Ressources déployées

Groupe de ressources `GR-WassimKSYAR`, région **France Central** :

| Ressource | Type |
|---|---|
| `vm-wassimK27-linux` | Machine virtuelle |
| `vm-wassimK27-linux_OsDisk_...` | Disque système |
| `vnet-wassimK27` | Réseau virtuel |
| `nic-wassimK27` | Interface réseau |
| `nsg-wassimK27` | Groupe de sécurité réseau |
| `pip-wassimK27` | Adresse IP publique |
| 2 comptes de stockage | Stockage |

## Vérifications effectuées

- **État de la VM** : `Get-AzVM -ResourceGroupName $rgName -Name $vmName -Status` affiche `VM running`.
- **Connexion SSH** avec l'utilisateur `azureuser` ; `hostnamectl` indique Ubuntu 22.04.5 LTS, noyau Linux 6.8.0-1073-azure, architecture x86-64, virtualisation `microsoft` (Hyper-V), modèle matériel « Virtual Machine ».
- **Ressources système** (`df -h`, `free -m`) : disque racine d'environ 29 Go (6 % utilisés), environ 4 Go de mémoire vive, pas de swap.
- **Mise à jour des paquets** : `sudo apt update` réussi (8 paquets pouvant être mis à jour).

## Fichiers

- `deploy-vm.ps1` : script de déploiement.
- `tpVM.pdf` : captures d'écran des vérifications. L'adresse IP publique et l'identifiant d'abonnement Azure ont été masqués.

La clé SSH privée n'est pas versionnée.
