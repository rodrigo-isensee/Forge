---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pqdemerge-hermetico
commit: 5c27665e18f8ed73dd6ded8a66079dfdb79ae4c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-21
---
# Review de segurança: v049-pqdemerge-hermetico (PR 1649, E1.3266)

## Gatilhos
Gatilhos: teste de um controle do Forge (BRIEF-BASE-ATUAL-CONFERIDO no `brief gerar`).

Escopo lido: o diff `2409765f6..5c27665e1` toca só `tests/` (`remoto_local.py` novo, `test_volta_por_delta.py`, `test_forge.py`), `changelog.d/v049-pqdemerge-hermetico.md` e os pareceres de review e QA. Não muda nada em `bin/`, `hooks/`, `scripts/`, `.githooks/` nem `.github/` (`git diff --quiet` deu rc=0).

## Detalhe dos achados
Não há achado. Volta 1: o delta lido é `ecf6af7b6..5c27665e1`. A rodada anterior, em `ecf6af7b6`, foi aprovada sem achado.

1. **O `bin/forge-check` continua sem gancho.** `base_local_atrasada` (`bin/forge-check:11670`) e `remoto_da_branch` (`bin/forge-check:9598`) estão iguais à base. O apoio novo não usa variável de ambiente, opção nem monkeypatch para desligar a conferência. Só monta o remoto que ela consulta. No PqDeMerge, o subteste novo afirma que a recusa é a do P2 (falta o parecer) e não a da base (`assertNotIn("BRIEF-BASE-ATUAL-CONFERIDO")`, `tests/test_volta_por_delta.py:859-862`). Com isso, a recusa da base deixa de poder mascarar a outra.
2. **O apoio `tests/remoto_local.py` não vaza ambiente nem rede real.** Todo `git` dele usa `sem_git_herdado` com `GIT_CONFIG_NOSYSTEM=1` e `GIT_CONFIG_GLOBAL=/dev/null` (`tests/remoto_local.py:18-20`). Saem as `GIT_*` herdadas, e com elas o `GIT_DIR` de um hook que levaria a escrita ao repositório real. A manutenção automática fica desligada. O `origin` é o caminho `--bare` dentro da pasta temporária do teste (`tests/remoto_local.py:34`). O remoto recebe `remoto_sem_manutencao`. Nada aponta para o RAIZ nem para um endereço de rede. O PqDeMerge mantém o `HOME` temporário e o `--raiz` no repositório do teste. O `ConferirBrief` passa a rodar o `gerar --branch` com `cwd` no repositório do teste (`tests/test_forge.py:5552-5555`), com a pasta removida no `addCleanup`. Antes, o `cwd` era o RAIZ, e o `ls-remote` ia ao origin real pela rede. Agora vai ao remoto local.
3. **Observação, sem achado.** O `rodar` do `ConferirBrief` (`tests/test_forge.py:5315-5316`) ainda herda o `os.environ` inteiro, só com o `gh` falso e o `HOME`. Isso já existia e está fora do delta. Sob um hook que exporte `GIT_DIR`, o teste falharia ou leria o repositório errado, mas não haveria escrita nem rede. Não há caminho de ataque.

Caso de abuso coberto pelo teste novo: nenhum novo. A mudança torna herméticos dois testes que já existiam e afirma o motivo da recusa do P2.

Testes rodados: `python3 -m unittest test_volta_por_delta.PqDeMerge test_forge.ConferirBrief.test_gerar_cita_as_decisoes_por_referencia_e_traz_a_marca_e_as_provas`, 3 testes, OK. A suíte inteira ficou verde no CI do PR no head `5c27665e1`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e execução dos testes afetados. Nada foi instalado.
