---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.48.9
branch: melhoria/v049-marca-0489
commit: 0c7c4366aa97a564b7722fb131fcacb2c3fdef0b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: release-0.48.9 (PR 1197, marca da 0.48.9 e leva contra a main, E2.4)

Escopo: `58124e9e..0c7c4366` (merge-base com a main até o Revisar-sha), 173 arquivos, 20 itens juntados por PR mais a marca. Depois do Revisar-sha a branch só recebeu documentos (pareceres de review, QA e devops e a correção 22f07e18 em docs/qa); nada no domínio.

Gatilhos: controles do Forge (hooks `_comum`, `agentes`, `pesado`, `recibo`), forge-check, catraca, workflow `espera.yml`, invariantes em tests/config.json.

## Resumo
Aprovado. Cada um dos 20 itens tem parecer de segurança `aprovado` em docs/security/<branch>.md. O commit revisado é igual ao head juntado, ou o que veio depois dele é só documento, mutante, teste ou merge da develop sem conflito (`forge-fechar, merge-tree limpo`). Única exceção de conteúdo: v049-espera-404, com 0d16d89b depois do parecer. Esse commit só toca tests/test_esperar_estado.py e um mutante: cobre o A1 do QA, e o workflow ficou igual ao revisado.

A marca (0c7c4366) só toca a versão, o CHANGELOG e os fragmentos que ela apaga: nada no domínio. Nenhuma regra com ID afrouxa: docs/regras/ não muda na leva, e tests/config.json só acrescenta invariantes (guarda do TaskStop, R-TETO e R-FLUXO); nenhum é removido. O PR 1197 não carrega `[afrouxa-regra]`, e não precisa.

## Controles mudados na leva (estado lido)
- hooks/_comum.py:2862 e :2868: o prazo do hook cresce com a carga (lida do kernel, sem ambiente nem rede) até o teto do merge, que cabe no timeout de 10 s. Ele nunca encurta, e a leitura roda sob o vigia: falha fechada mantida (v049-hook-prazo).
- hooks/agentes.py:135 e hooks/pesado.py:175: o semáforo passa a ler o cgroup. Sem cpu.stat a carga dá None, e o semáforo espera em vez de liberar. FORGE_CGROUP só aperta e é registrado como escape. A folga de memória cai de 6 GB para max(piso, 3 GB), por ordem do dono (E1.272, 04/12 15:01), com o motivo no código. A base forjável em cpu-anterior.json fica na mesma fronteira de pesado.json, já aceita no parecer do item.
- hooks/recibo.py:83 e :103: com o quadro sem cartões (`0 abertos`), o P da fala vale, mas a versão, o N de T e a forma continuam exigidos. O afrouxamento só cobre o caso em que o contador não tem P para ditar.
- .github/workflows/espera.yml:63: só o 404 ganha 3 tentativas. Qualquer outro erro, ou o 404 que persiste, sai vermelho: nunca grava success nem pending sem ter lido os jobs.
- Catraca (v049-catraca-afrouxa-rqa): o rótulo `afrouxa-regra` passa a valer só para as regras declaradas no título. Aperta o controle, não afrouxa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas que faltam no PATH (lacuna, nada instalado; R-CUSTO): o varredor de segredos, os linters de workflow e o SAST. A varredura de segredos da leva fica com o CI e o secret scanning nativo. Nada rodado aqui além de leitura do diff e git (ordem do dono de 04/12: sem suíte nem mutantes na máquina). A suíte vale pelo CI do PR 1197 no head, conferido antes do envio.
