---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-heredocs-teto-cpu
commit: ceb333676a7d26db2a6fe5b6891f2c8bc7d26557
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (E1.3276, PR 1650, conserto do teto de CPU do hook conformidade)

## Achados
- A1 (recomendado) hooks/conformidade.py:2303 · o filtro tira as regras so_forge fora do Forge também nas `~/`, que o laço aplica sempre (o ramo `~/` vem antes do so_forge); sem gatilho hoje (nenhuma regra `~/` é so_forge), mas uma futura some do veredito. Espelhe o laço ou recuse a combinação em politica_valida.

## Sondas

## Parecer
Aprovado. O conserto cabe no item (cerca de 60 linhas de código em `hooks/`, um comportamento: custo do hook) e o teto do teste de heredocs não muda.

Ponto central, o veredito do filtro `alguma_regra_alcanca` igual ao do laço inteiro de `caminho_barrado`, lido regra a regra contra `casa` e `em_qualquer_lugar`:
- âncora (texto antes do primeiro `*`, sem a barra do fim): todo `rel` que `casa` com a regra começa por ela, no arquivo, na pasta (`rel + "/" == c` incluso) e no curinga (o `re.match` exige o prefixo literal); tirar a barra só afrouxa o filtro;
- trecho `"/" + c.rstrip("/")`: se `em_qualquer_lugar` acha `"/" + c` em `posix + "/"`, o trecho está em `posix`; o filtro ignora o `no_claude_do_home`, de novo só mais largo; as de `PELA_COPIA_PRINCIPAL` exigem `em_qualquer_lugar` no laço e entram nos trechos;
- `so_forge` fora do Forge: o laço faz `continue` nas regras do projeto, e o filtro as tira; a única diferença é a `~/` com `so_forge` (A1), sem caso na política atual (`hooks/conformidade.json`: as nove `so_forge` são do projeto).
Sonda própria do A1 (política com uma `~/` so_forge injetada, fora do Forge): filtro `None`, laço `R-CONFORMIDADE`; com a política real, nada a barrar a mais.

Caches: `varrer_comentarios` devolve `frozenset` e `heredocs` passa a devolver tupla de `namedtuple`, nenhum chamador muta o resultado (`tirar_heredocs`, `fora_da_gramatica_com_heredoc`, `sem_os_corpos`, o corpo do `--body`); `raiz_e_projeto` e `modulo_de_parecer_da_copia` leem o disco uma vez por decisão, antes de o comando rodar, como já liam; a chave `(pasta, alvo)` cobre o `cd` na linha. `nome_do_caminho` em `hooks/parecer.py` é o `Path(...).name` com `lru_cache`, mesmo valor.

Testes e mutantes: `tests/test_hook_conformidade_custo.py` compara o veredito com e sem filtro em nove caminhos, dentro e fora do Forge, com o controle do que o laço barra; rodei os 5 testes (OK) e os mutantes de `tests/mutantes/v049-heredocs-teto-cpu.json` e `-3.json` (10 de 10 morreram, um por erro do teste declarado). As specs antigas realinhadas (`gh-merge-admin.json`, `v0480-graphql-ilegivel-4.json`, `v0481-f1p2-c1b2-3.json`) seguem o mesmo mutante sobre o texto novo; a mutação das seis specs do diff está verde no CI.

Commits: quatro, Conventional Commits em português, um `perf` e três `test`; fragmento em `changelog.d/`.

- ci: ceb333676a7d26db2a6fe5b6891f2c8bc7d26557 verde
`gh pr checks 1650` no head: tudo verde fora `bateria (espera parecer)` e `catraca (espera rótulo)`, pendentes.
