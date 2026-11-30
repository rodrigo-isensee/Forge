---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-regra-sonda-pelo-lugar
commit: ef1fefb748b2917d71194891b20741dcd513a3f9
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-30
---
# Review de segurança: v048 (PR 1047, regra da citação pelo lugar, 1ª rodada, E14.711)

Revisor: security-engineer, não o autor. Diff lido por inteiro (`b8a052cd..ef1fefb7`, 4 arquivos: `docs/regras/R-BRIEF.md`, `skills/briefs-e-conferencia/autor-ate-o-merge.md`, `tests/config.json`, fragmento do changelog). Pergunta do brief: a citação pelo lugar abre brecha para a volta deixar de cumprir o achado?

- ci: ef1fefb748b2917d71194891b20741dcd513a3f9 verde (run 46401029171: as cinco partes da suíte, passos, verificações longas, python 3.14, instalação, teto de pulados, árvore provada, catraca e conferência verdes; `gh pr checks 1047` rc=0)

## Gatilhos
Gatilhos: controle do Forge (regra `R-BRIEF` e o ponto PAR-P1 da skill `briefs-e-conferencia`, que governam o que a volta precisa cumprir).

## Análise
- O texto bate com a DECISÃO DO DONO de 30/11 06:56 (B) e com a E14.699: o desvio do literal só vale quando a cópia esbarra numa trava do selo; o lugar é o parecer (arquivo, `commit:`, `S<n>`/`A<n>`), sem reescrever o texto do revisor; fora desse caso, a cópia segue literal. Os dois trechos novos ficam presos por invariante (`tests/config.json`), então não somem em silêncio.
- A ferramenta não mudou e continua fechada: `conferir_volta` (`bin/forge-check:5164-5176`) ainda reprova o brief de volta sem a marca `(<tipo> <sha> A<n>)` de cada bloqueante ("falta achado") e sem a linha `(sonda ...)` com a entrada igual à do parecer ("falta sonda", "difere"); `sondas_no_corpus` (`bin/forge-check:4526-4556`) ainda exige a entrada em `tests/` do head. Um brief que só cite a sonda pelo lugar não passa no selo hoje. A regra não afrouxa nenhum controle mecânico; para o achado, a marca já é uma citação pelo lugar.
- O lugar citado é imutável na prática: o parecer vive em `docs/reviews|qa|security/`, de escrita exclusiva de cada revisor (hook `conformidade`), e o `commit:` do frontmatter localiza a versão no git. O autor da volta não consegue reescrever o trecho que vai cumprir.
- Único risco (A1, abaixo): o dia em que a ferramenta aceitar a sonda pelo lugar, a garantia de que a sonda entra no corpus de regressão passa a depender só da conferência manual das três revisões.
- As remoções de texto em `R-BRIEF.md:13-14` ("(sha256)" e as flags do `brief gerar`) só encurtam a regra: o selo, o hash e o hook `agentes` continuam descritos e protegidos pelos invariantes da linha 762 de `tests/config.json`, que seguem passando no CI.

## Achados
- A1 (recomendado) skills/briefs-e-conferencia/autor-ate-o-merge.md:11 · não explorável: a regra não diz que a sonda citada pelo lugar ainda precisa estar no corpus `tests/` do head; quando a ferramenta aceitar a citação, mantenha a cobrança de `sondas_no_corpus` e de "falta sonda" lendo a entrada do parecer citado.

## Detalhe dos achados
**A1 (recomendado, severidade baixa).** Evidência: `skills/briefs-e-conferencia/autor-ate-o-merge.md:11` e `docs/regras/R-BRIEF.md:14` trocam a cópia literal por "as três revisões conferem", sem citar o corpus; a garantia mecânica de hoje está em `bin/forge-check:4526-4556` (`sondas_no_corpus`) e `bin/forge-check:5170-5176` (C-5). Caminho: não há atacante externo; o risco é o processo. Se um PR futuro ensinar o selo a aceitar `(sonda ...)` pelo lugar sem levar a entrada junto, a volta pode passar com a sonda fora de `tests/`, e a regressão do bloqueante deixa de ser coberta por máquina. Hoje não acontece: a ferramenta reprova o brief sem o literal. Correção mínima: acrescentar à frase da skill "e a sonda segue no corpus da branch (PAR-P1)", e, no PR que mudar a ferramenta, a marca pelo lugar deve resolver a entrada no parecer da `--ref` (`pareceres_da_ref`, só pareceres deste pedido) e passar pelas mesmas checagens. Esforço P. Dono: tech-lead (texto); quem mudar `bin/forge-check` depois.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do diff, do pedido (decisão de 30/11 06:56) e de `bin/forge-check`; CI do head. Sem segredo no diff (só texto de regra e configuração de teste); `gitleaks` não necessário para este diff.
