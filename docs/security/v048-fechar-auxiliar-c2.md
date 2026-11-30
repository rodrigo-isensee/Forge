---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-fechar-auxiliar-c2
commit: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496
parecer: aprovado
revisor: forge:security-engineer
data: 2026-11-29
---
# Review de segurança: v048 (E14.538, PR #1034, FECHAR-LINKS-DOS-AUXILIARES resto C2, 1ª rodada)

1ª rodada no head `88ab1f8e`, base `develop` (`ec7f8cf3`). Diff: `bin/forge-fechar` (+40/-17), 7 testes em `tests/test_forge_fechar.py` (`AuxiliarConferido` 4, `LimparComCopiaConferida` 2, mais os 3 de link que voltaram a rodar com o caminho novo), o ajuste em `tests/test_fechar.py`, os mutantes M1 a M4 novos e duas specs antigas realinhadas (IL-M71 e o M4 de `v048-fechar-links-auxiliares.json`).

- ci: 88ab1f8e9bb188e6836ab90eaf7d2b5f6ae20496 verde

## Gatilhos
Gatilhos: execução de script da fábrica (auxiliares do forge-fechar) conferida contra a develop, janela entre conferir e executar (C2 da segurança do #983).

## Achados
- A1 (recomendado) bin/forge-fechar:1485 · a recusa do carregar (blob difere ou caminho ausente) some no 2>/dev/null de par_de_promocao e o P1 diz "não está na tabela de promoções; a versão não é X.Y.Z" (:1502); o mesmo no aviso do dry-run (:1822). Falha fechada, mas o operador lê a causa errada.

## Sondas

## Detalhe dos achados

**C2 do #983: fechado.** `bin/forge-fechar:414` guarda o commit da `origin/develop` em `develop_conferida` logo depois do fetch, no mesmo `copia_da_develop` que confere o próprio script. `:419-420` resolvem uma vez os blobs esperados de `tests/catraca.py`, `bin/forge-copia` e `scripts/promover-homolog.py` nesse commit (objeto imutável; o fetch posterior não os muda). O `carregar` (`:377-389`) lê o arquivo uma única vez (`f.read()`), calcula o blob desses bytes, recusa se diferir do esperado ou se o esperado for `ausente` (`:398`), e faz `compile` e `exec` desses mesmos bytes, com `__file__` real. Não há segunda leitura do disco entre a conferência e a execução, nem `.pyc`: trocar o arquivo depois da conferência não muda o que roda. Os quatro pontos de chamada usam o loader: `:991` (forge-copia do `--limpar`), `:1262` (promover no 1c, que também cobre o P2 do `--promover`), `:1483-1485` (catraca em `par_de_promocao`) e `:1813-1822` (catraca no aviso do dry-run). Não sobrou chamada `python3 -I` direta a esses três arquivos (`grep` no head).

**Dispensas da conferência, só no modo de teste.** Esperado vazio só acontece sem `develop_conferida` (`:397`), o que exige `FORGE_FECHAR_TESTE=1` e `FORGE_FECHAR_COPIA_LIVRE=1` (`:410`); `blob_promover` vazio só com `promover_teste`, que só nasce de `FORGE_PROMOVER` dentro de `FORGE_FECHAR_TESTE=1` (`:255-258`; a variável nasce vazia em `:128`). Fora do modo de teste não há caminho que rode auxiliar sem conferência. Recusa em cada caminho falha fechada: `par_de_promocao` vira `die` no P1 (`:1502`), o 1c vira `die` (`:1263`), o `--limpar` mantém a cópia e sai com 3, e o dry-run só avisa (não age).

**Isolamento do `-I`.** `python3 -I -c` não põe o cwd nem a pasta do script no `sys.path`, então o `-c` não importa nada da worktree da branch.

**A1 (recomendado, no delta).** Evidência acima. Caminho: não há ganho para atacante; é diagnóstico de uma recusa de segurança. Quem opera o `--promover` com o catraca local diferente do da develop recebe a mensagem de versão fora da tabela e procura o problema no lugar errado. Severidade baixa. Correção mínima: em `par_de_promocao` e no aviso do dry-run, deixar o stderr do carregar passar (tirar o `2>/dev/null` ou capturá-lo e anexá-lo à mensagem do `die`/aviso). Esforço P. Dono: tech-lead.

**Cartão (fora do delta, não volta): vizinhos dos auxiliares conferidos rodam do disco.** O catraca conferido põe a própria pasta no `sys.path` e importa `neutralidade` (`tests/catraca.py:39-40`); o forge-copia importa `forge_disco` (`bin/forge-copia:44-45`); o promover chama `bin/forge-check` pelo caminho (`scripts/promover-homolog.py:45`, `:158-161`). Esses arquivos não são conferidos contra a develop. Sonda local (não prova bloqueante, por isso fica aqui): em `$TMPDIR`, `tests/catraca.py` igual ao do head e `tests/neutralidade.py` com um `print("VIZINHO-NAO-CONFERIDO-RODOU")` anexado; o loader de `:377-389` com o blob certo do catraca imprime a marca e sai 0. O comentário de `:376` já assume que o auxiliar "acha os vizinhos como antes", e o cartão C2 nomeia só os três auxiliares, então não é defeito deste PR. Caminho realista é o mesmo do C2 (cópia local suja ou trocada pelo próprio usuário ou por um agente na mesma máquina), com ganho de execução no processo do fechamento. Correção sugerida (cartão FECHAR-VIZINHOS-CONFERIDOS): conferir também, contra `develop_conferida`, os módulos importados pelos três auxiliares (hoje `tests/neutralidade.py` e `bin/forge_disco.py`) e os executáveis que o forge-fechar e o promover chamam pelo caminho (`bin/forge-check`, `bin/forge-changelog`, `bin/forge-contador`), ou rodar tudo de uma árvore extraída do commit conferido. Dono: tech-lead.

**Testes e mutação, refeitos por mim.** `AuxiliarConferido`, `LimparComCopiaConferida`, `AuxiliaresPeloLink` e `LimparPeloLink`: 9 testes OK localmente. `bin/forge-mutante tests/mutantes/v048-fechar-auxiliar-c2.json` no `88ab1f8e`: M1 (`:382`), M2 (`:397`), M3 (`:398`) e M4 (`:420`) morreram. Os testes cobrem catraca diferente e ausente, promover diferente (para no 1c com a mensagem de recusa) e forge-copia destrutivo diferente (a cópia fica, código 3). Não há teste da recusa em `par_de_promocao` no `--promover`; o M1 a cobre pelo loader comum, e o A1 trata a mensagem.

**Estática.** `shellcheck -x bin/forge-fechar` rc=0.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: leitura do diff, sonda local em `$TMPDIR`, os testes novos, a mutação, o shellcheck e os checks do CI. Não estão no PATH: `gitleaks`, Semgrep CE, `osv-scanner`, `zizmor` e `actionlint`; fica como lacuna. O diff não traz dependência, workflow nem segredo.
