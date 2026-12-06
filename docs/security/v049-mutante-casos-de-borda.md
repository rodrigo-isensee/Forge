---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-casos-de-borda
commit: 5d84dbe2735aa48b502e412e1b7e53cfd145090b
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1269, árvore limpa do forge-mutante, E1.658)

- ci: 5d84dbe2735aa48b502e412e1b7e53cfd145090b run 47585948193 (CI) success (10 partes da suíte, passos, verificações longas, pareceres, python 3.14, instalação, teto de pulados); run 47585948149 (Catraca) success; run 47585948161 (Obsoletas) success. O head do PR avançou para 12ef7d29, que só acrescenta `docs/reviews/v049-mutante-casos-de-borda.md` (fora do domínio)
- local: os dois testes novos, um por vez, OK no 5d84dbe2 (`ArvoreQueMuda.test_nao_rastreado_fora_do_parecer_ainda_para_a_rodada`, `ArvoreQueMuda.test_parecer_solto_nas_tres_pastas_nao_para_a_rodada`); nenhum mutante local

## Gatilhos
Gatilhos: controle do Forge (conferência da árvore de trabalho do forge-mutante), analisador de entrada (linha do `git status --porcelain`)

## Pergunta e resposta
O que a árvore limpa passa a deixar passar: só a linha `?? docs/(reviews|qa|security)/<nome sem /, " nem \>.md` cujo caminho não atravessa link (`bin/forge-mutante:1080-1089`). Isso não muda o resultado da rodada: cada mutante roda numa cópia `clone --shared --no-checkout` + `checkout` do commit (`bin/forge_apoio_testes.py`, `montar_copia`), e arquivo não rastreado da raiz nunca entra nela; o executor recebe `sys.path` da cópia e da pasta do script, e a pasta `bin/` não rastreada segue contando como mudança.

Dimensões conferidas (sonda local num repositório de brinquedo, `git status` real, `core.quotePath` true e false):
- código disfarçado: `.py` em docs/security conta; `.md` com código não é carregado por nada da rodada (nem importável) e não chega à cópia.
- link: `docs/security/link.md` apontando para `bin/` conta (o `realpath` difere); o caso está no teste novo.
- `../`: o porcelain nunca emite `..` (caminho relativo à raiz) e o regex não aceita `/` no nome; o teste novo fixa a linha literal.
- subpasta: o porcelain colapsa em `?? docs/security/sub/` (não termina em `.md`) e com `-uall` o `/` no nome não casa: conta.
- quebra de linha, tab, aspas, não ASCII e espaço: o git põe o caminho entre aspas, e o regex recusa `"`: conta (falha fechada; o parecer com espaço no nome também para a rodada, sem risco).
- `core.quotePath=false` com U+2028 ou U+0085 no nome: o `splitlines` parte a linha, mas os dois pedaços contam (nenhum casa o filtro sozinho sem uma linha idêntica já na árvore antes da rodada, e mesmo aí o arquivo escondido não chega à cópia). Comportamento anterior ao PR, sem ganho para quem escreve na árvore.

Sem caminho de ataque realista: quem escreve na árvore durante a rodada (outro agente da mesma máquina) não muda o veredito pelo que o filtro deixa passar, porque o veredito vem do commit. Sem achados.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff e de `montar_copia`, sonda local do `parecer_solto` com `git status` real (sem rede, sem mutação), os dois testes afetados, `gh pr checks 1269` e `gh api .../check-runs` do 5d84dbe2. Varredura de segredos não se aplica (diff sem configuração nem credencial); gitleaks e o SAST não estão no PATH (lacuna registrada, sem efeito neste diff).
