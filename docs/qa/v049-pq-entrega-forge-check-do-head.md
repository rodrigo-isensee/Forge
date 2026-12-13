---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-pq-entrega-forge-check-do-head
commit: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-09
---
# QA: v049 PQ-ENTREGA-COM-FORGE-CHECK-VIGENTE (E1.1190, PR 1364)

Classe C (sensível da catraca: `bin/forge-check`). Diff testado: `c6f8567d..5d1f0429` (base efetiva após o rebase do autor). Sem especificação de UX nem contrato de API: as obrigações são as do cartão e do corpo do PR; o teste do autor (8 testes) foi lido contra elas.

- ci: 4ad5d75f741578a7899a8d6d2d90ed919a97ee8f verde

## Critério → teste → resultado
| Critério (obrigação do cartão) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| No Forge, item que cita `bin/forge-check` recebe o PQ com o `bin/forge-check` da cópia (brief de código) | `Gerar.test_1` | caminho exato | passou (vermelho na base) |
| Módulo `bin/forge_*.py`, glob e `./bin/forge-check` valem | `Gerar.test_2` | variantes do caminho | passou (vermelho na base) |
| Parecidos (`forge-checklist`, `forge-check-2`, `forge_run.pyc`, `forge-x`, `stacks/x/bin/forge-check`) e fora do Forge seguem `forge-check` | `Gerar.test_3` | limite do padrão, fora do Forge | passou (vermelho na base, API ausente) |
| Brief sem `Cobre:` não quebra e segue o vigente | `Gerar.test_8` | `coberta` vazio | passou (guarda; passa na base, esperado) |
| Conferência não muda: PQ `bin/forge-check entrega` não roda nem reprova | `Gerar.test_4` | `conferir_provas` | passou (guarda; passa na base, esperado) |
| Volta lê a linha `- arquivos:` do brief anterior (interpretação: o gêmeo do brief mensagem é o `brief gerar --volta`) | `Volta.test_5` | arquivos só no brief anterior | passou (vermelho na base) |
| Volta sem o conferente, ou fora do Forge, segue o vigente | `Volta.test_6`, `Volta.test_7` | negativas da volta | passou (guardas; passam na base, esperado) |
| Custo dos hooks (corpus) dentro da alçada de +0,5% | CI parte 3/10 e `tests/provas/v0479-corpus-custo.md` | teto do corpus | verde no CI; +553 passos (+0,008%) |

A interpretação do cartão (gêmeo = `gerar_volta`) confere: `gerar_volta` é o único outro ponto que monta o PQ `forge-check entrega` do autor (`bin/forge-check:5716`); as demais ocorrências do texto são conferência ou mensagem de recusa. A regex de correção do brief (`\bforge-check entrega\b`, linha 11717) casa também `bin/forge-check entrega` e preserva o prefixo; o PQ do head cai em `conferir_provas` sem o atalho "é esta conferência" (que só casa o início `forge-check entrega`), e o `Gerar.test_4` guarda que isso não reprova.

## Cenários e resultado real
Provas rodadas por mim na cópia `/root/.forge-contrib/wt/v049-pq-entrega-forge-check-do-head-qa-engineer`, head `5d1f0429`:

- `python3 -m unittest tests.test_pq_entrega_do_head`: `Ran 8 tests ... OK`.
- Vermelho antes do verde, `bin/forge-testes --vermelho c6f8567d --modulos test_pq_entrega_do_head`: `vermelho: base=c6f8567d8dca head=5d1f0429eb76 módulos=test_pq_entrega_do_head (restrito por --modulos)`; revertidos à base: `bin/forge-check`, `bin/forge-testes`, changelog, `tests/apoio_volta_unica.py`, `tests/provas/v0479-corpus-custo.md`. Contagem: `não prova (passa na base)=4; prova (API ausente)=1; prova (asserção)=3`. Provam: `test_1`, `test_2`, `test_3`, `test_5`. Os quatro que passam na base (`test_4`, `test_6`, `test_7`, `test_8`) são guardas negativas de comportamento que a base já tinha e que o item não pode quebrar; nenhum teste cai no HEAD. Saída 0.
- `bin/forge-mutante --cobertura --base c6f8567d`: lista só `bin/forge-check:11175` (M1) e `:11464` (M4) como "declarado, não provado" (a cobertura não roda os mutantes). Cada linha de guarda mudada tem mutante: o return da função (M1), a regex (M2), a volta (M3), o `Cobre` (M4). A troca do comando no f-string do PQ está guardada pelos testes 1 e 5 (prefixo `bin/forge-check entrega`).

### Mutantes: recusado pela carga, veredito apoiado no log do autor (decisão do time, 11:11)
`bin/forge-mutante tests/mutantes/v049-pq-entrega-do-head.json` recusou nesta máquina, nada executado: `forge-mutante: o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75 ou acima. Nada foi executado; tente de novo quando a carga baixar.` (sem veredito). Não rodei à mão, como decidido. O log `-tech-lead.log` citado na decisão traz só a mesma recusa (3 linhas, sem M1 a M4); o veredito real do autor está em `/tmp/claude-0/forge-mutantes-melhoria-v049-pq-entrega-forge-check-do-head.log`, no head `d0b8b952`, com spec de hash `92a0b50ad616...` (igual ao `sha256sum` da spec no head `5d1f0429`):
```
M1 · morreu · bin/forge-check:11175
M2 · morreu · bin/forge-check:11169
M3 · morreu · bin/forge-check:5716
M4 · morreu · bin/forge-check:11464 · (erro) o teste declarado deu erro sob o mutante e passa sem ele
rc=0
```
Entre `d0b8b952` e `5d1f0429` só mudaram `tests/apoio_volta_unica.py` e `tests/provas/v0479-corpus-custo.md` (`git diff --stat d0b8b952 HEAD`): o código e os testes mutados são os mesmos, então o log vale para o head. Leitura de cada mutante contra o teste que o mata:
- M1 (`and` vira `or`): com `or`, `forge=False` com item `E1.1` passa a emitir `bin/forge-check`; `Gerar.test_3` afirma o vigente nesse caso (e `Volta.test_7` na volta). Mata.
- M2 (tira o `(?<![\w./-])`): `stacks/x/bin/forge-check` passa a casar; `Gerar.test_3` (subteste desse caminho) afirma `forge-check`. Mata.
- M3 (a volta só lê `entregar`, sem `anteriores`): o `- arquivos:` está só no brief anterior e o achado é `src/app.py`; `Volta.test_5` espera `bin/forge-check` e cairia em `forge-check`. Mata.
- M4 (`if True`): sem `Cobre`, `dados["etapas"][None]` levanta erro; `Gerar.test_8` quebra. Mata (erro com controle verde).
Esse veredito é apoio de leitura, não rodada minha.

### Janela de carga
`/sys/fs/cgroup/cpu.pressure` não existe (PSI desligado); lido o `cpu.stat`. Início: `usage_usec 38781643827`, `nr_throttled 65256`, `throttled_usec 12302978767`. Fim: `usage_usec 38872157224` (+90,5 s de CPU), `nr_throttled 65264` (+8), `throttled_usec 12303342099` (+0,36 s). Os testes rodados são curtos (8 casos, vermelho em 9 s) e não dependem de prazo; a carga só impediu o `forge-mutante`.

### Check-run do head
`gh pr checks 1364` no `5d1f0429`: verdes a suíte (10 partes), `catraca (conferência)`, `catraca (conferência verde, falta rótulo)`, `instalação (python 3.14)`, `teto de pulados`, `árvore já provada na develop`, `bateria (passos)`, `bateria (python 3.14)`, `bateria (verificações longas)`, `bateria (suíte verde, falta parecer)` e `bateria (pareceres)`. Ficam de fora, por esperarem parecer ou rótulo: `bateria` (`bateria (espera parecer)` pendente) e `catraca` (falha por falta do rótulo do dono; `catraca (espera rótulo)` pendente).

## Acessibilidade e permissões
Sem interface. Sem permissão nova: a função só escolhe o texto do PQ.

## Revalidação no head 4ad5d75f (E1.1201, escopo incremental)
O que mudou desde o parecer em 5d1f0429: só o merge da develop c625a89e. O forge-check parecer delta aponta bin/forge-testes (o conflito do merge, resolvido mantendo as duas linhas da tupla); o restante do merge é da develop (outros pedidos) e não toca o código nem os testes deste pedido.
- Confere: git diff c625a89e 4ad5d75f -- bin/forge-testes mostra uma linha só, a tupla FORGE_CHECK com "test_pq_entrega_do_head", "test_teto_maquina_memoria". O mapa de bin/forge-check (forge-testes --listar bin/forge-check) roda os dois módulos. Nada mais do pedido mudou: bin/forge-check, tests/test_pq_entrega_do_head.py e tests/mutantes/v049-pq-entrega-do-head.json iguais ao parecer anterior.
- Rodados: python3 -m unittest tests.test_pq_entrega_do_head = Ran 8 tests ... OK; python3 -m unittest tests.test_teto_maquina_memoria = Ran 15 tests ... OK.
- Sem mutante novo: o delta não muda linha de guarda; o veredito M1 a M4 do parecer anterior segue valendo.
- CI do head (gh pr checks 1364, run no 4ad5d75f): verdes a suíte (10 partes), catraca (conferência), instalação, teto de pulados, árvore já provada na develop, bateria (passos), bateria (python 3.14), bateria (verificações longas), bateria (suíte verde, falta parecer) e bateria (pareceres). Fora do critério, por esperarem parecer ou rótulo: bateria e catraca.
