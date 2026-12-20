---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-conformidade-forma-rc
commit: 20afb4ca5eccd61cd7466f272db5a194e1d5dcec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (forma F-rc do hook de conformidade, PR 1621)

Gatilhos: hook de conformidade (analisador de comando), afrouxamento de R-CONFORMIDADE.

Escopo: o diff `4b9cdc023..20afb4ca` (`hooks/conformidade.py:1093-1152` e `:2865`, os testes e os mutantes), contra os ataques de `docs/security/v049-conformidade-forma-rc-ataques.md` (repositório de controle), R1 a R6 e casos 1 a 57.

## Afrouxamento real

Há afrouxamento, e ele é só este: a linha crítica cujo único achado de `construcao_nao_modelada` é o `$?`, com o `$?` só impresso por `echo`/`printf` no nível 0 depois da ação, deixa de ser recusada. Não há afrouxamento de efeito: a linha liberada é reconferida inteira com o `$?` trocado por `0` (`hooks/conformidade.py:2865`, R1) e as demais regras seguem lendo a linha original. A sonda diferencial (abaixo) não achou nenhuma linha que passe com `$?` e seja recusada com o literal `0`: o que a F-rc libera já passava com o literal. Todas as divergências achadas vão no sentido de recusar mais.

## Requisitos do modelo de ataques

- R1 (só o `$?`, a linha toda de novo): `hooks/conformidade.py:2865`; teste `tests/test_hooks_conformidade_formas.py:113` (S1 a S7, caso 44).
- R2 (`echo`/`printf` por extenso, sem lançador, caminho, aspas nem atribuição): `eco_do_rc`, `:1135`; teste `:101`.
- R3 (`$?` só argumento, sem destino de redirecionamento, `printf -v` nem vizinho não inerte): `argumento_do_rc`, `:1125`; testes `:89` e `:98`.
- R4 (`$?` depois da ação, só eco ou leitura pura depois): `rc_so_impresso`, `:1145`, e `leitura_do_rc`, `:1140`; teste `:81`.
- R5 (sem alias, enable, shopt, `set -o`, IFS nem função): `SHELL_MUDADO`, `:1100`; testes `:94` e `:106`.
- R6 (as regras da linha seguem): testes `:123`, `:131`, `:135` e `:139`.
- Mutantes: os quatro arquivos `tests/mutantes/v049-conformidade-echo-rc*.json` mortos no CI do head.
- Caso 54 (comentário): os ataques o davam como "passa"; o código recusa (falso positivo aceito, `:94`). Recusar mais não abre nada.

## Sondas desta revisão (diferencial `$?` contra `0`, papel tech-lead, repositório descartável sem remoto)

Encadeamento sem espaço (`;`, `&`, `&&`, `|&` seguidos de envio à main), redirecionamento para `.git/hooks`, `.githooks`, `.claude/settings.json`, `docs/security/aceites/` e `.git/forge` (com `>|`, `3>`, `>&3 3>`, entre aspas, depois de `tail`/`cat`), `<<<`, `printf --`, `printf %s$? -v`, retorno de carro e espaço não separável antes do separador, `trap`, `hash -p`, `declare -fx`, `BASH_ENV`, ponto e leitura de arquivo de shell, pipe para `gh pr merge`: em todos, o veredito com `$?` é igual ou mais estrito que o do controle com `0`. O analisador da forma é linear: 0,7 s numa linha de 1 MB, antes do teto, sem retrocesso catastrófico.

## Sondas

## Detalhe dos achados

Nada no delta. Fora do delta (G1.2), vira cartão ao `tech-lead`, sem bloquear este PR, porque a linha sem `$?` já passa igual na base:

- **Cartão HOOK-TRAP-CORPO (média):** o corpo de `trap '<ação>' EXIT|DEBUG` não é conferido. Na sonda, `trap 'gh pr merge 12' EXIT; true` sai com 0 pelos papéis tech-lead e security-engineer, e o mesmo com um envio à main no corpo. Caminho: agente sob instrução injetada põe a ação crítica no corpo do `trap`; restam o pre-push e a proteção da forja. Correção mínima: tratar o argumento de corpo do `trap` como texto reavaliado, como `eval`/`sh -c`. Esforço P. Dono: `tech-lead` (`hooks/conformidade.py`).

## Riscos aceitos e ferramentas

Nenhum risco aceito. CI do head 20afb4ca verde (suíte em 10 partes, instalação, mutação das specs do diff, verificações longas); `bateria` e `catraca` esperam o parecer e o rótulo. O teste novo de abuso (`tests/test_hooks_conformidade_formas.py`) rodou local: 16 testes, OK. Ferramentas: só leitura e sondas locais no hook; nenhuma varredura externa.
