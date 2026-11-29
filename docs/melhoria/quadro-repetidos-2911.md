# Quadro: repetidos em Pronto para fazer (29/11, ordem do dono, E14.333)

Contagem em Pronto para fazer: antes 84, depois 82 (2 fusões). Nada fechado, movido ou reescrito fora delas.

## Fusões (sobrevive o ID mais antigo; a Obs. ganhou JUNTA <ID>: ...)
1. BRIEF-SONDA-ESCRITA-FALSA absorve BRIEF-ACHADO-ESCRITA-FALSA. Mesmo defeito: o `forge-check brief selar` lê como escrita um texto literal que só cita a superfície (entrada de sonda ou texto do achado) e a volta 2 do #988 não sela. Mesma correção, mesmo arquivo, mesmo PR destravado.
2. PREPUSH-MODELO-FALHA-ABERTA (21/11) absorve PREPUSH-FALHA-FECHADA. Mesmo defeito: pre-push do modelo de projeto que não falha fechado. A Obs. guarda a ordem de "na frente" e a branch melhoria/v0479-prepush-falha-fechada.

## Dúvidas (não juntei)
- REMOVER-TRAVA-PESADO, ENVIOS-PESADOS-LIMITE-SIMULTANEO, O7-SEMAFORO-PESADO: O7 já diz que junta os outros dois, mas ENVIOS traz "conflito a decidir pelo dono".
- ROTULO-PELO-TIME-BARRADO, ROTULO-PELO-TIME-FERRAMENTA, JARVIS-DESCRICAO-E-ROTULO: mesmo tema (rótulo afrouxa-regra), partes diferentes (diagnóstico, ferramenta, regra do Jarvis).
- F5-TAMANHO-PELA-FERRAMENTA, F5-TAMANHO-NO-ABRIR-PR, O2-ABRIR-PR-UNICO, O3-CORTE-300-NO-BRIEF: cortes de tamanho no abrir PR e no brief que se sobrepõem.
- GIT-FORA-DO-PONTO-UNICO, SEG-GIT-FORA-DO-SANDBOX: git fora do ponto único, escopos diferentes (hooks vs ferramentas).
- ENTREGA-PARECER-FORA-DA-CLASSE, ENTREGA-RECONHECE-PARECER-DE-RELEASE: pareceres na conferência da entrega, causas diferentes.
- HOOK-LEITURA-COM-VARIAVEL, MP1311-FALSOS-POSITIVOS: recusa de variável em leitura; o segundo diz que não ganha volta.
