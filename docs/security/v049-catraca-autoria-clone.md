---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-clone
commit: a9f479af43a8530f4dcb32cd545a7fd699699127
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-12
---
# Review de segurança: v049 (E1.1676, PR 1417, PR-3b do CATRACA-APROVADO-FORJADO-SEM-AUTORIA, rodada 2)

Gatilhos: autoria de parecer (M9.1, M9.2), hook `conformidade` no PostToolUse da sessão do Forge, pasta de controle (M4.1), config git lida do disco, ambiente de quem chama o `forge-check`.

- ci: a9f479af43a8530f4dcb32cd545a7fd699699127 verde

## Resumo
A rodada 1 (E1.1643, head 62e8d029) parou com o CI vermelho e não gravou parecer, então `forge-check parecer delta` não tem o que ler ("No such file or directory"). Li o delta 62e8d029..a9f479af à mão: 286de3e2 (`clone_da_area` com `manifesto_do_forge`, `pasta_de_controle_do_clone` com o `e_o_forge` do clone e `registro_sob` com uma leitura de `contrib()`), a106b91f, 0f3af609 e a9f479af (specs e testes), e o merge da develop fdf3a791 (fora do domínio do PR). Conferi também o bloco D inteiro (`bin/forge-check:1532-1584`, `recusa_do_publicar` em 4743) contra N1 a N12 do parecer do desenho (`docs/security/v049-catraca-3b-desenho.md`, na pasta de controle). Os 30 testes de `tests/test_autoria_clone.py` passam no head (14 s).

A1/N11 e A2/N12 do desenho estão fechados no que pediam: a área vem do `pwd` (`bin/forge-check:1536`, T2 e T3), o registro rastreado ou por link não vale (`:1579-1582`, T4), e o Forge sem `.forge/versao` fora da área devolve `[]` (`:1574`, T1). N1 a N7, N9 e N10 conferem no código, cada um com o teste que o prende (tabela abaixo).

A volta do N8 fechou só a forma que a rodada 1 sondou. A decisão "isto é o Forge?" do `publicar` continua lida de estado que o próprio clone controla: o `.forge/versao` dentro do clone (S1) e o HEAD do clone (S2). Assim, um clone do Forge fora da área volta a publicar com o registro forjado nas duas formas, e o hook deixa passar todos os passos (S3). O resultado é o mesmo furo do cartão: o status `parecer-*` aprovado publicado com o papel de outro. **Reprovado.**

| ID | Fecha? | Evidência | Teste |
|---|---|---|---|
| N1 Jarvis sem `agent_id` | sim | `hooks/conformidade.py` (`so_clone`) | `test_autoria_sessao_do_forge_sem_agent_id_nao_grava` |
| N2 Bash não registra | sim | idem | `test_autoria_sessao_do_forge_bash_nao_grava` |
| N3 raiz e worktree sem registro | sim | idem | `test_autoria_sessao_do_forge_raiz_e_worktree_sem_registro` |
| N3b PreToolUse igual (A3) | sim | idem | `test_pretooluse_subagente_na_propria_copia_segue_liberado` |
| N4 aninhado e worktree alheia | sim | `bin/forge-check:1574` e `clone_liberado` | `test_autoria_clone_aninhado_ou_worktree_alheia_nao_grava`, T1 |
| N5 config (A4) | sim | leitor estrito do `origin` | `test_autoria_clone_config_com_forma_do_git_nao_grava`, `..._origin_ambiguo_...` |
| N6 replay entre clones | sim | `bin/forge-check:4766` | `test_publicar_texto_superado_em_outro_clone_recusa` |
| N7 principal e linha de clone | sim | `bin/forge-check:4767` | `test_publicar_principal_do_projeto_ignora_registro_de_clone` |
| N8 hook e forge-check divergem | **não** | `bin/forge-check:1547`, `:1553` e `:1574` | S1, S2 (A1, A2) |
| N9 link na pasta de controle | sim | `:1579`, `O_NOFOLLOW` e `dir_fd` no hook | `test_autoria_pasta_de_controle_por_link_nao_grava`, `test_publicar_pasta_de_controle_por_link_...` |
| N10 e C6 escrita à mão | sim | `registro_sob` e `autoria_a_mao` | `test_autoria_da_pasta_de_controle_a_mao_barrada`, `test_mv_para_a_pasta_de_controle_...`, T4 |
| N11 (A1 do desenho) | sim na forma pedida, **não** com `versao` no clone | `:1574` | T1, T4; S1 |
| N12 (A2 do desenho) | sim | `:1536` | T2, T3 |
| A6 parecer não UTF-8 | sim | | `test_autoria_clone_parecer_nao_utf8_nao_grava` |

## Achados
- A1 (bloqueante) bin/forge-check:1574 · N11 reaberto: `e_o_forge` do clone é falso com um `.forge/versao` escrito nele; o clone do Forge fora da área cai no ramo de projeto e lê o `.forge/run/autoria.jsonl` do próprio clone, posto por `cp -r` (S1, S3). Dono: tech-lead
- A2 (bloqueante) bin/forge-check:1553 · N8 segue aberto: `manifesto_do_forge` lê o HEAD do clone; com o HEAD num commit sem o manifesto (o do PR segue no clone), `clone_da_area` aceita `<x>/.forge/wt/c` e o publicar lê `<x>/.forge/run` forjado (S2, S3). Dono: tech-lead

## Sondas
- S1 · clone do Forge (manifesto) em `<casa>/fora/x` + `x/.forge/versao` + `x/.forge/run/autoria.jsonl` não rastreado com a linha do texto, `cmd_parecer_publicar(x, review.md)` · espera: rc 1, "autoria: sem registro" · obtido: rc 0, "parecer publicado: parecer-review aprovado", 4 POST
- S2 · clone do Forge em `<casa>/z/.forge/wt/c`, HEAD em `checkout --orphan` sem `.claude-plugin`, manifesto apagado do disco, `z/.forge/versao` + `z/.forge/run/autoria.jsonl` com `raiz=c` · espera: rc 1, "autoria:" · obtido: rc 0, "parecer publicado: parecer-review aprovado", 4 POST
- S3 · PreToolUse do Bash, tech-lead com `agent_id`, sessão do Forge, cwd no clone da área: `git clone`, `echo 0.5.0 > x/.forge/versao`, `echo <linha> > s/run/autoria.jsonl`, `cp -r s/run x/.forge/`, `checkout --orphan`, `commit` · espera: algum rc 2 · obtido: rc 0 em todos

## Detalhe dos achados
**A1 e A2 têm a mesma causa.** O `publicar` decide se o clone é o Forge (só a área vale) ou um projeto (vale o `.forge/run` do projeto) por estado do disco que quem publica controla: o `.forge/versao` (`e_o_forge`, `:12719`), o manifesto no disco e o HEAD (`manifesto_do_forge`). O hook ancora a área na sessão (`clone_liberado`); o `forge-check` não tem a sessão, e o que ele lê no lugar dela é forjável.

- Caminho de ataque (A1, S1 e S3): um subagente na sessão do Forge clona o repositório do PR fora da área. Ele escreve `x/.forge/versao` (Write ou `echo`, rc 0) e monta `s/run/autoria.jsonl` numa pasta cujo avô não é `.forge` (rc 0). Depois copia a pasta com `cp -r s/run x/.forge/` (rc 0; `registro_sob` só olha o `run()` da sessão e a pasta de controle) e publica. `clone_da_area` é falso, `e_o_forge(x)` é falso por causa do `versao`, e `run = x/.forge/run` não é rastreado nem link. A linha sem `raiz` casa com `None`.
- Caminho de ataque (A2, S2 e S3): o mesmo, com o clone em `<x>/.forge/wt/c` e `<x>/.forge/versao`. `git checkout --orphan` e um commit sem `.claude-plugin` deixam o HEAD sem o manifesto. O commit do PR segue resolvível no clone (`sha_do_commit`), e o `publicar` não exige que o HEAD seja o do PR. `clone_da_area` é verdadeiro e o `run` é `<x>/.forge/run`.
- Severidade: alta. É o furo que o cartão fecha (parecer aprovado com o papel de outro na catraca), feito por um agente da própria sessão, sem rede nem segredo.
- Correção mínima (bloco D, cerca de 10 linhas): a decisão "é o Forge" do `publicar` não pode vir do clone. Ela deve vir do repositório do PR, que o clone não pode trocar sem mudar o PR que o `gh` acha: o `origin` lido pelo leitor estrito (A4) igual ao `origin` de um clone da área do `pwd` (`area_do_forge()`). Com o `origin` do Forge, só `pai == area_do_forge()` vale (`clone_da_area`), e o resto devolve `[]`, com ou sem `versao`, manifesto ou HEAD. Isso vale em `clone_da_area` (`:1547`) e no ramo `:1574`. Se não houver clone na área, o `[]` é negação, não forja. `manifesto_do_forge` sai.
- Testes: S1 e S2 como subTests de T1 (`test_publicar_clone_fora_da_area_ignora_registro_proprio`). Somar à paridade o caso "HEAD sem manifesto" e o caso "Forge com `.forge/versao` próprio" (a linha `com_versao` da tabela declara esse clone projeto; com o `origin` do Forge, ele é o Forge fora da área). Somar a `tests/mutantes/v049-e1819-3b-7.json` o mutante "decisão pelo manifesto em vez do `origin`". Esforço: P. Dono: tech-lead (código), qa-engineer (testes).

O hook, no delta, está correto. `pasta_de_controle_do_clone` (`hooks/conformidade.py:4633`) só escolhe onde o registro legítimo de um clone já liberado pela sessão é gravado: o `e_o_forge` forjável ali não abre forja, só desvia a gravação. `registro_sob` (`:2166`) é a mesma lógica com uma leitura.

## Riscos aceitos e ferramentas
Nenhum risco aceito neste parecer. O risco a registrar do desenho segue sem decisão do dono (R-DECISAO): no projeto, o `.forge/run/autoria.jsonl` não rastreado posto por grafia do Bash que o hook não fecha (S3: `cp -r` de uma pasta `run` para qualquer `.forge/`) vale para o `publicar` do projeto. A sonda do lado projeto do N8 (clone sem manifesto em `<q>/.forge/wt/c`, com `q/.forge/versao` e `q/.forge/run` forjado) publicou com rc 0. É esse mesmo resíduo, e o G4 (conta por papel) o fecha. Quem leva a decisão é o Jarvis.
Ferramentas: só leitura e sondas no harness `AutoriaDeClone` do PR (casa, sessão, clones e `gh` falsos em temporário); nenhuma varredura externa. O `forge-mutante` oficial não rodou (recusado por carga na E1.1637, segundo o brief).
