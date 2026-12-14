---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-init-sem-cascata
commit: c070656be9323957c29a78b2b606d6796c77327f
parecer: reprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-14
---
# QA: v049, PR 1478 (forge-init sem a troca em cascata)

Passada única (`R-QA`, classe de controle de `bin/`), 1.ª rodada, escopo completo no diff `f8fdb2ce..c070656b`: `bin/forge-init` (função `preencher` em Python isolado, uma passada, no lugar da cascata de `sed`), o teste novo, a spec de mutantes do pedido e a âncora realinhada na spec `v0479-k152-prepush-sem-deps`. O head remoto hoje (`d8a9e77d`) só soma o parecer de review sobre o `commit:` acima; nenhum arquivo testado mudou.

- ci: c070656be9323957c29a78b2b606d6796c77327f verde

## Achados
- A1 (bloqueante) bin/forge-init:80 · mutante sobrevive: trocar `os.fsencode(v)` por `v.encode("ascii","ignore")` passa todos os testes de ForgeInit e do k152; nenhum teste usa valor não ASCII. Falta teste com acento/CJK em --nome ou --descricao e mutante na spec (R-QA).

## Critério → teste → resultado
Não há especificação de UX nem `CA-n` (correção de fábrica); as obrigações são o pedido C1 (E1.2106) e `R-QA`.

| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| C1: valor com outro marcador entra como digitado (sem cascata) | `ForgeInit.test_valor_com_outro_marcador_entra_como_digitado` | marcador dentro do valor; `&`, `\|`, `\1` literais | passou no head; falha na base (ver abaixo) |
| C1: arquivo do modelo passa pelo preenchimento | mesmo teste + mutante de cópia crua | arquivo sem troca | passou; mutante morreu |
| Marcador de instalar trocado pelo comando da stack | `ForgeInitGravaOComandoDeInstalar` (âncora realinhada) | marcador na lista de chaves | passou; mutante morreu |
| Valor vazio | sondagem à mão (CT-02) | vazio | passou (sem teste automatizado, ver CT-02) |
| Valor não ASCII | sondagem à mão (CT-05) | acento, CJK, emoji | correto à mão, sem teste que o proteja (A1) |
| Resto do modelo igual ao de antes | sondagem à mão (CT-06) | árvore inteira, modos de arquivo | idêntico |

## Cenários e resultado real
- CT-01 vermelho antes do verde. Teste novo contra o `bin/forge-init` da base, numa cópia descartável: falha com `AssertionError ... # AXYZB` (a cascata trocou `{{DESCRICAO}}` dentro do nome); no head, `Ran 1 test ... OK`. Pelo `bin/forge-testes --vermelho f8fdb2ce32170374f4bc97a771633c7ca29a7798 --modulos test_forge`, a saída (1117 s no total) diz `base=f8fdb2ce3217 head=d8a9e77d2ca0`, revertidos à base `bin/forge-init`, o fragmento de changelog e o parecer de review, e traz `tests.test_forge.ForgeInit.test_valor_com_outro_marcador_entra_como_digitado · H=ok · B=falha · prova (asserção)`; contagem `prova (asserção)=1`, `não prova (passa na base)=679`, `falha da entrega=1`. A falha é `PesosDaSuite.test_pr_nao_aumenta_os_modulos_sem_peso`, `H=falha · B=falha`: cai também na base e na cópia do `--vermelho`, e passa isolada na cópia do QA (`Ran 1 test ... OK`); não depende do diff (o `bin/forge-init` não entra nele); a causa na cópia do `--vermelho` não foi investigada. Por isso o veredito do comando saiu 1, e registro aqui a causa em vez de omiti-la; a bateria do CI (suíte em 10 partes, verde) cobre o teste.
- CT-02 valor vazio: `--nome "" --descricao "" --pronto ""` termina com 0; a árvore gerada é igual à da base (a única diferença é o nome do diretório, que dá o nome do projeto).
- CT-03 marcador repetido: `--nome "{{PROJETO}}{{PROJETO}}"` e `--descricao "x{{STACK}}x"` saem como digitados, sem reentrada.
- CT-04 `{{` sem fechar: `--nome "Proj {{ sem fechar"` e `--descricao "{{DESCRICAO"` saem literais, rc 0.
- CT-05 não ASCII: `--nome "Açaí ção 日本語 😀"` e `--descricao "ñ é ü"` saem intactos em CLAUDE.md, rc 0. Sem teste automatizado: A1.
- CT-06 resto do modelo igual: `forge-init` da base (extraída por `git archive`) e do head, mesmos argumentos (`--nome "Demo ção" --descricao 'Desc & x | y \1 é' --pronto "npm test && a|b"`): `diff -r` sem diferença nos 43 arquivos; nenhum arquivo executável perdeu o modo. O modelo tem 39 arquivos, todos texto, exceto dois `.gitkeep` vazios.
- CT-07 especiais de shell no valor (`$HOME`, crase, aspas): entram literais (o valor vai por argumento, nunca por shell).
- CT-08 `python3 -m unittest tests.test_forge.AntiDuplicacao` (sem `-I`): `Ran 2 tests ... OK`.

## Mutação (`R-QA`)
Spec do pedido e spec k152 numa só rodada de `bin/forge-mutante`, na cópia do QA, depois do commit:
- spec `v049-init-sem-cascata`: 2 de 2 morreram (`bin/forge-init:85` volta à cascata; `bin/forge-init:181` cópia crua). Um mutante por linha de guarda mudada: a lista cobre as duas guardas novas (`preencher` e a chamada).
- spec `v0479-k152-prepush-sem-deps`: 8 de 8 morreram, incluindo a âncora realinhada (`bin/forge-init:79`, a chave do marcador de instalar fora da lista), que mata pelo teste `ForgeInitGravaOComandoDeInstalar`.
- Mutantes à mão do QA (Python, `PYTHONDONTWRITEBYTECODE=1`, cópia descartável, testes de ForgeInit e do k152): trocar a ordem de duas chaves (pronto rápido e detecção) morreu; tirar `re.escape` sobreviveu, mas é equivalente (`{` sem número é literal na expressão regular, e os marcadores só têm letras e `_`); trocar `os.fsencode` por codificação ASCII com descarte sobreviveu: é o A1.

## Permissões, erros e acessibilidade
Sem tela, usuário ou API: não se aplica. Erro: `--sem-versionar` fora de um repositório git segue recusado como antes (visto na sondagem).

## Janela de carga
Sem E2E nem medida de velocidade, nada a registrar; o `forge-mutante` das mutações à mão do QA chegou a recusar por carga acima do teto com o `--vermelho` rodando ao lado, e por isso essas foram feitas por script em cópia descartável.

## Delta para a volta
Para o A1: um teste com valor não ASCII em `ForgeInit` e um mutante na spec do pedido (`os.fsencode` trocado por codificação ASCII). Nenhum outro arquivo precisa mudar.
