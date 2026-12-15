### Adicionado
- forge-copia clone lê os objetos da base de objetos conferida do origin por --reference-if-able (só a base de estado() com forge.conferida, sem link nem alternates, de origin https://github.com/<dono>/<repo> e com a pasta de estado fora do allowWrite do sandbox, a mesma conta do base --atualizar), e sem ela clona como antes e avisa o motivo; a sombra do varrer --apagar lista a mesma base antes do alternates da cópia (v049 E1.2170, corte C2 do COPIA-LEVE-DISCO)
### Corrigido
- forge-copia clone sai sem checkout (--no-checkout): a árvore da branch padrão do origin não é gravada antes de o switch levar a cópia ao ponto pedido (v049, A1 do review no PR 1488)
