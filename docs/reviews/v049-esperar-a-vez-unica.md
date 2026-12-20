---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-a-vez-unica
commit: 766d74fdd1904149b3ca375e85bfa5f2b63d90ff
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3103, PR 1622, item E1.3080), revalidação da volta

- ci: 766d74fdd1904149b3ca375e85bfa5f2b63d90ff verde

## Parecer
Aprovado no head 766d74fd. Sem afrouxamento real: o delta só aperta a guarda do plano dirigido do pre-push (um arquivo a mais recusado como link) e soma testes; nenhuma guarda sai, nenhum teste perde asserção.

Delta lido (`forge-check parecer delta`, rc=0): intervalo `b4344bc9..766d74fd`; no domínio, só o commit 766d74fd (o resto do intervalo são os pareceres de review, QA e segurança). Arquivos: `.githooks/pre-push:585`, `bin/forge-testes:267` (MAPA), `tests/mutantes/v0456-e13.json:9-10`, `tests/mutantes/v049-esperar-a-vez-unica.json:35-43`, `tests/test_pre_push_link_apoio.py:5-70`, `tests/test_testes_tocados.py:115`. O resto da branch ficou como lido na rodada de b4344bc9; o veredito dela não muda.

Conferido no delta:
- A1 e S1 da segurança (e o A1 recomendado da rodada anterior deste parecer): a condição da função `afetados` (`.githooks/pre-push:585`) passa a recusar também `bin/forge_semaforo.py` como link, ao lado de `bin/forge-testes` e `bin/forge_apoio_testes.py`; recusado, cai na suíte inteira (falha fechada), como os outros dois.
- Teste de comportamento do ramo de falha: `test_semaforo_que_e_link_para_fora_do_clone_recusa_o_plano_sem_rodar_o_codigo` reproduz a sonda S1 (link comitado para arquivo de fora do clone que grava uma marca) e exige suíte inteira, sem a frase do plano dirigido e sem a marca. Mutante novo em `tests/mutantes/v049-esperar-a-vez-unica.json` tira só o trecho do semáforo e aponta esse teste.
- A spec antiga da guarda do apoio (`tests/mutantes/v0456-e13.json`) foi reapontada para a linha nova: o `para` tira só o trecho do apoio e mantém o do semáforo, então segue provando a guarda do apoio sozinha, com o mesmo teste. `forge-mutante --cobertura --base b4344bc9` local: `.githooks/pre-push:585` coberta pelas duas specs.
- A2 da segurança: `GuardaCobreOsModulosCarregados` lê os `spec_from_file_location(... Path(__file__).resolve().parent / "<módulo>")` do `bin/forge-testes` (acha os dois de hoje, linhas 108 e 113) e exige cada um na linha da guarda; o mínimo de 2 avisa se o padrão de carga mudar (checklist 11). É teste de classe, que lê a fonte; a prova da guarda é o teste de comportamento acima.
- MAPA: `test_pre_push_link_apoio` entra nos módulos de `bin/forge_semaforo.py`, com a expectativa em `tests/test_testes_tocados.py`.
- Local, na minha cópia, com TMPDIR do sandbox: `tests.test_pre_push_link_apoio` 4 OK. A mutação local não rodou (o semáforo da máquina recusou, carga acima do teto); vale a do CI no mesmo sha: `mutação (specs do diff)` verde para `v0456-e13.json` e `v049-esperar-a-vez-unica.json`.
- Tamanho: 2 linhas de código (`.githooks/pre-push` e o MAPA), dentro do teto H1. Commit em Conventional Commits, mensagem clara.
- CI do head 766d74fd (run 50679242215): todos os checks concluídos verdes, inclusive suíte 10/10, instalação e mutação; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`. Depois dele, a branch tem só os pareceres de segurança e QA (087aa169, dbd63167), ambos aprovados no mesmo head.
