# Playbook 1 - Brute force SSH / compte compromis

| Élément | Valeur |
|---|---|
| Déclencheurs | R1 (5712, 5763), R2 (100001) |
| Techniques | T1110.001, T1078 |
| Gravité | Moyenne (R1), Haute (R2) |
| Automatisation | Wazuh Active Response `firewall-drop` (10 min) + notification Telegram |

## 1. Préparation
- Agent Wazuh actif sur toutes les machines, Active Response activé, iptables disponible.
- Liste des IP d'administration légitimes (à mettre en liste blanche dans `<white_list>` du manager).

## 2. Détection et analyse
- Alerte Telegram reçue → ouvrir le dashboard, filtrer `rule.id: (5712 or 5763 or 100001)`.
- Identifier : IP source, comptes visés, nombre de tentatives, machine cible.
- Si R2 (succès après échecs) : considérer le compte comme **compromis**.

## 3. Confinement (automatique puis manuel)
- Automatique : l'IP source est bloquée 10 minutes par `firewall-drop`.
- Manuel si R2 : verrouiller le compte (`usermod -L <compte>`), tuer ses sessions (`pkill -u <compte>`).

## 4. Éradication
- Changer le mot de passe du compte, vérifier `authorized_keys`, cron et sudoers (R5-R7).
- Passer SSH en authentification par clé uniquement (`PasswordAuthentication no`).

## 5. Reprise
- Déverrouiller le compte avec le nouveau mot de passe, surveiller 24 h.

## 6. Retour d'expérience
- Délai de détection et de blocage mesurés, seuils à ajuster, ajout de fail2ban / MFA en perspective.
