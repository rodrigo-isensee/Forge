---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1263, revalidação E1.609, volta 1)

Delta lido (`forge-check parecer delta`): `1d0e1b1e..6b1f172b`, no domínio só `tests/catraca.py` (`violacoes_do_rotulo_declarado`, `:2271-2296`) e `tests/test_catraca.py` (classe `RotuloDeclaradoNoTextoDoPr`); fora do domínio, os pareceres, o fragmento do changelog e as specs de mutantes. A rodada anterior (aprovado em `1d0e1b1e`) fica no git; o que não está no delta não foi relido. O commit por cima (`22820c86`) só traz o parecer de review.

## Gatilhos
Gatilhos: controle do Forge (catraca, arquivo protegido `tests/catraca.py`; R-CONFORMIDADE).

- ci: 6b1f172bb68cb96f741455782f82a8d9c7dbbee2 verde
- Check-runs do próprio `6b1f172b`: suíte 1/10 a 10/10, baterias (pareceres, passos, 3.14, verificações longas), instalação, teto de pulados e `catraca (conferência)` em success; `catraca` sai como `catraca (conferência verde, falta rótulo)`, a espera do rótulo do dono, não defeito. Rodei só a classe afetada (11 testes, OK), sem suíte nem mutação local.

## Conferência do delta
- Normalização do corpo (`:2279`): comentário HTML removido antes, depois NFKC e remoção de U+200B a U+200D, U+2060 e U+FEFF; a linha (`:2280`) aceita marcação no início (lista, citação, negrito). `unicodedata` já é importado (`:32`); o corpo vem sempre como texto (`os.environ.get("PR_BODY", "")`, `:2635`), então sair o `or ''` não abre `None`.
- Qualificador `real (catraca)` (lookahead em `:2280`): com a linha do modelo o `pr-texto` não dá vermelho e o PR fica com a espera do passo de regras. Isso só troca vermelho por espera: sem o rótulo válido do dono o check exigido `catraca` continua sem verde no nome exato (passo de regras inalterado). Nenhum caminho que reprovava na base passa a passar; a mudança segue "só aperta" em relação à base.
- Falha fechada mantida: a leitura do evento (`rotulos_do_evento`) não mudou; a mensagem nova só muda o texto da correção.
- Testes do delta: `test_grafia_que_a_tela_mostra_igual_conta` (cada grafia do A1), `test_linha_do_modelo_sem_rotulo_fica_com_a_espera`, `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo` (três casos) e o comentário multilinha em `test_sem_a_linha_ou_com_ela_em_comentario_passa`; guardas em RD-M9 a RD-M13 (spec `-2`).

Achados anteriores: A1 (grafias que a tela mostra igual) fechado em `:2279-2280`, com um caso por grafia listada no teste novo, rodado aqui.

## Achados
- A2 (recomendado) tests/catraca.py:2279 · não explorável: a trava é o passo de regras. Ainda escapam grafias que a tela mostra igual: hífen suave (U+00AD), entidade HTML (`R&oacute;tulo`), tag HTML (`<b>Rótulo:</b>`), dois-pontos escapado (`Rótulo\:`) e lista numerada (`1. Rótulo:`).
- A3 (recomendado) tests/catraca.py:2280 · não explorável: só atrasa o CI do próprio PR. `^[\s>*_+-]*` com re.M cruza linhas: corpo de 65536 quebras leva 17 s (base: 15 s, mesmo defeito; corrige meu "sem retrocesso catastrófico" da rodada 1).

## Sondas

## Detalhe dos achados
A2 · evidência `tests/catraca.py:2279-2280`; sonda local da normalização e do regex: não casam `Ró` + U+00AD + `tulo: sem afrouxamento`, `R&oacute;tulo: …`, `<b>Rótulo:</b> …`, `Rótulo\: …`, `1. Rótulo: …`. Caminho: o autor escreve a declaração numa dessas grafias; a conferência não dispara e o PR volta à espera do regras (rótulo do dono exigido). Ganho: só o texto enganoso ao dono; nenhuma trava contornada. Severidade baixa. Correção mínima: remover a categoria Cf inteira (como `CATEGORIAS_FORA` em `:1876`, que cobre U+00AD), decodificar entidades e tirar tags e `\` antes do regex, e aceitar `\d+[.)]` no prefixo; um caso por grafia no teste. Esforço P. Dono: autor do PR. A família é aberta (homóglifos), por isso não bloqueia.

A3 · evidência `tests/catraca.py:2280` (e `:2276` na base); sonda local: `"\n"*65536` leva 17,4 s no regex novo e 15,1 s no da base; `" "*65536` é instantâneo; `"<!--"*16384` leva 3,3 s no `<!--.*?-->`. Caminho: o autor do PR enche o corpo de linhas vazias; o passo `pr-texto` do próprio PR demora dezenas de segundos. Ganho: nenhum (o job é do PR dele e fica bem abaixo do `timeout-minutes: 10` de `.github/workflows/catraca.yml:34`). Severidade informativa. Correção mínima: trocar `\s` do prefixo e entre `R[óo]tulo` e `:` por `[ \t]` (a sonda cai a 0,0 s). Esforço P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática do delta, a classe afetada de testes e sondas locais do regex; nenhuma varredura de segredos ou dependências se aplica (sem dependência nova nem segredo no delta).
