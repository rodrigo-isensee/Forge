---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-arvore
commit: ee59089ec647ec5ca15f3096425388c8fd74b207
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1177, E1.180)

Escopo: `bin/forge-mutante` no diff `829e6f41..ee59089e` (o `--conferir` sem `--rev` lê a árvore de trabalho, I-074), testes novos em `tests/test_forge_mutante.py` e o único consumidor desse modo no Forge, `bin/forge-abrir-pr`.

## Gatilhos
Gatilhos: controle do Forge (portão do `forge-abrir-pr` que confere as specs de mutante antes do PR).

## Achados
- A1 (bloqueante) bin/forge-abrir-pr:58 · o portão chama `--conferir --base` sem `--rev`; com o I-074 (bin/forge-mutante:1300) passa a ler a árvore, não o HEAD que exige igual ao remoto: spec velha ou com isenta que não bate, corrigida ou apagada só no disco, sai rc 0 e o aviso some (S1, S2, S3)

## Sondas
- S1 · repositório de prova: commit com spec cujo `de` não está em lib.py; `forge-mutante --conferir --base <base> --rev HEAD` · espera: rc 1 · obtido: rc 1, `M1 · o trecho aparece 0 vezes em lib.py`
- S2 · mesmo commit, spec corrigida só na árvore; `forge-mutante --conferir --base <base>` (a chamada do forge-abrir-pr:58) · espera: rc 1 (o commit do PR segue errado) · obtido: rc 0, `conferidas`, aviso de árvore suja só no stderr
- S3 · mesmo commit, spec apagada só na árvore (`rm`, sem commit); `forge-mutante --conferir --base <base>` · espera: rc 1 · obtido: rc 0, `conferidas: o trecho de cada spec do diff está no lugar`

## Detalhe dos achados
**A1.** Evidência: `bin/forge-mutante:1300` troca o padrão do `--rev` (árvore no `--conferir`) e `bin/forge-mutante:900` só avisa no stderr; `bin/forge-abrir-pr:58` chama sem `--rev`, e `bin/forge-abrir-pr:59-60` descarta stdout e stderr quando o rc é 0, então o aviso de árvore suja nunca aparece. O mesmo portão exige o HEAD igual ao remoto (`bin/forge-abrir-pr:85-92`): o objeto do PR é o commit, e o portão de mutante passou a julgar outra coisa. Caminho de ataque: o agente autor (o ator que o Forge trata como capaz de contornar portão) corrige ou apaga a spec no disco sem commitar, roda `forge-abrir-pr`, o portão sai limpo e o PR abre com a spec quebrada no commit. O CI cobre só parte: o `ConferirTodas` da suíte confere o `de` das specs do HEAD (fora as pendentes), mas a `linha_base` das isentas só é conferida no modo `--base`, que o CI não roda; a isenta velha passa. Severidade: média (controle do Forge enfraquecido em silêncio, sem caminho remoto). Correção mínima: em `bin/forge-abrir-pr:58`, acrescentar `"--rev", "HEAD"` à chamada (o comportamento antigo, coerente com o `conferir_remoto`), com um teste em `tests/test_forge_abrir_pr.py` de árvore suja cuja spec do commit não confere e o portão falha. Esforço: P. Dono: o autor do PR (`developer`).

O resto do diff está correto pelo lado da segurança: `ler(None, ...)` passa por `alvo_seguro` (`bin/forge-mutante:510-520`, sem link simbólico no caminho, dentro da raiz, só arquivo regular, então FIFO ou dispositivo não trava a leitura); o `cwd` é a raiz nos dois caminhos (`os.chdir` em `base_do_diff` e `specs_do_rev`), então os nomes do `git ls-files` e do `git diff` batem com o `Path.cwd()`; a spec por link simbólico sai rc 2 e o arquivo vigiado por link simbólico conta como ausente (testes `test_link_simbolico_para_fora_nao_se_segue` e `test_arquivo_ou_spec_apagados_na_arvore_valem_como_apagados`, rodados aqui: OK); a `linha_base` segue lida do merge-base no commit (`ler_no_commit`), não da árvore. Leitura sem teto de tamanho antes do `fonte` já existia no `git show`; sem regressão.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI do head ee59089e todo verde (`gh pr checks 1177`, rc 0, instalação incluída). Mutante da spec do item não rodado: carga da máquina acima de 8 (`/proc/loadavg` 11.94) e o achado não depende dele. Ferramenta de varredura de segredos ausente no PATH (lacuna; o diff não toca configuração nem credencial).
