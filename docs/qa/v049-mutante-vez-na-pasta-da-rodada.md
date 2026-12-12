---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta-da-rodada
commit: 897c8a5a34588187b6e76cf0c39b2d818366852e
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 PR-2b, o forge-mutante pede a vez no registro do projeto da rodada (E1.1524)

- ci: 897c8a5a34588187b6e76cf0c39b2d818366852e verde

`gh pr checks 1394` no head: todos os checks concluídos em `pass` (suíte partes 1 a 10, bateria passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados, catraca (conferência), árvore já provada na develop); os de push na develop `skipping`. Fora do escopo, como manda o brief: `bateria` e `bateria (espera parecer)` esperam o parecer. As 50 falhas de `test_forge_mutante` no sandbox são as da base; o CI verde é a prova, sem suíte local.

## Escopo conferido (diff contra a base `34899e71`)
`bin/forge-mutante` (assinatura `esperar_a_vez(raiz, pasta)`, `cwd=pasta` no hook, `main` passa `Path.cwd()`), `bin/forge-testes` (mapa: `test_mutante_vez_na_pasta`), `tests/test_mutante_vez_na_pasta.py`, spec `tests/mutantes/v049-mutante-vez-na-pasta-da-rodada.json` e fragmento do changelog.

## Pontos pedidos
- Vez no registro do projeto: `main` faz `os.chdir(git rev-parse --show-toplevel)` (linha 1869) antes de `esperar_a_vez(..., Path.cwd())` (linha 1917), então `pasta` é o toplevel da rodada, mesmo de subpasta (A2). O hook continua lido de `raiz` (`Path(raiz)/"hooks"/"pesado.py"`) e o `teto_sem_vez(raiz, ...)` também (A1, guardado pelas 3 guardas do PR-2a, mantidas).
- Prefixos de que dependem SR-M2, M1, M2 e M7: os trechos `de` das specs `v049-mutante-vez-na-pasta` e `v049-mutante-teto-sem-vez` (`hook = Path(raiz)...`, os dois `teto_sem_vez(raiz, ...)`, `sys.path.insert`, `return None if r.returncode == 0 else`, `if recusa:  # E1.358`) estão em linhas que o diff não tocou. As únicas linhas executáveis alteradas são o `subprocess.run(... cwd=pasta ...)` e a chamada em `main`, que nenhuma spec anterior usa como `de`.
- Nenhum teste afrouxado: do diff dos testes saem só o `mkdir` de `sub` e o `x.txt` do `setUp` (o teste de subpasta cria o seu), uma linha em branco e texto de docstring; nenhum assert removido; sem `skip` nem `expectedFailure` no diff. Os 3 testes do PR-2b entram sem `expectedFailure` (6 de 6 no módulo).
- Mapa: `test_mutante_vez_na_pasta` incluído na linha de `bin/forge-testes`.

## Vermelho antes do verde
Os 3 testes novos exigem o código novo: a docstring do ponta a ponta registra que na base o hook roda com cwd no plugin, sem `.git`, e sai 0 sem marcar a vez; a prova de que não são vácuos é a mutação abaixo (os 2 mutantes derrubam os testes de fora e de subpasta). Não rodei `forge-testes --vermelho` (brief: sem suíte nem mutação).

## Mutação (rodada pelo Controlador fora do sandbox; só li o log)
`/root/.forge-contrib/mutante-1394.log`: `rev=897c8a5a3458`, rc=0, sem `(erro)` e sem `sobreviveu`.
- SP-M3 (`cwd=pasta` para `cwd=raiz`): morreu, `bin/forge-mutante:1757`.
- SP-M5 (`Path.cwd()` para a raiz do plugin): morreu, `bin/forge-mutante:1917`.
Cobertura da lista contra o diff: as duas linhas de guarda mudadas (o `cwd=` do hook e o argumento da chamada em `main`) têm um mutante cada; nenhuma linha de guarda ficou sem mutante.

## Critério → teste → resultado
O pedido não traz `CA-n`; a obrigação é a vez pedida no projeto da rodada (E1.1490).
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Rodada de fora: evento na pasta do projeto, não na do plugin | `test_forge_mutante_de_fora_pede_a_vez_na_pasta_do_projeto` | cwd do evento, `argv == ["--rodada"]`, plugin sem evento | passou no CI; SP-M3 e SP-M5 morrem |
| Rodada de subpasta manda o toplevel (A2) | `test_forge_mutante_de_subpasta_manda_o_toplevel` | cwd em `projeto/sub`, evento só no toplevel | passou no CI; SP-M3 e SP-M5 morrem |
| Hook real grava a vez em `projeto/.forge/run/pesado.json` e não no plugin (A5) | `test_a_vez_real_aparece_no_registro_do_projeto_e_nao_no_do_plugin` | `erros.log` ausente, `bin/` inteiro no plugin | passou no CI |
| Hook e medida do plugin, nunca do projeto (A1) | 3 guardas do PR-2a | hook do projeto presente; prazo ilegível | passaram no CI |

Guarda contra suíte vazia: os testes não percorrem pasta e afirmam `returncode` e o conteúdo do evento.

## Janela de carga
Não se aplica: sem rodada de velocidade ou E2E; só leitura do CI, do log e do diff.

## Resultado
Aprovado. Sem achado, bug nem cartão novo.
