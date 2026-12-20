---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-specs-teste-sumido
commit: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-18
---
# Review de segurança: v049 (PR 1595, specs de mutante com teste que existe)

Primeira rodada (E1.2870), diff inteiro contra a `develop` (Base-sha 573b5309bf609df96253ee48d3a51d433d27eb36): 3 commits, 4 arquivos, só JSON em `tests/mutantes/` (heredoc-rapido.json, heredoc-rapido-p2.json, v047-ambiente-sobrevive-1.json) e o fragmento `changelog.d/v049-specs-teste-sumido.md`. Nenhum código de hook, script, workflow nem `tests/config.json` muda. O head do PR (0c308061) só acrescenta o parecer de review sobre o Revisar-sha.

Gatilhos: guardas de hook (`hooks/conformidade.py`, `hooks/_comum.py`) e do devcontainer (GH_TOKEN fora do container, clone só do remoto), tocadas só pela spec de mutante que as confere.

**Afrouxamento real: não.** Antes, as três specs citavam testes que não resolviam (`Hooks.test_fixtures`, dividido em fatias, e dois nomes antigos de `PrepararEstacao`), e os mutantes delas não eram conferidos. Agora citam testes que existem e matam o mutante. Nenhum mutante sai, nenhum vira equivalente, nenhuma guarda muda de texto.

## Achados

## Sondas

## Detalhe dos achados
As specs de mutante dos hooks não perdem guarda. Conferi mutante a mutante, aplicando o `de`→`para` numa cópia exportada do head (`git archive 70bc4fdc`) e rodando só o teste que a spec cita:

- Guardas de `hooks/conformidade.py` (sentinela, valor e cache de `_regras`, externo que desliga o so_forge, par raiz/home e realpath do home), em tests/mutantes/heredoc-rapido.json:12,32,42,52,62,82: `test_fixtures_fatia_1` sozinho mata cada uma (de 1 a 245 falhas). A do realpath do home, em :92, morre com `test_fixtures_fatia_3` (1 falha), a fatia onde está a fixture que a prova. As 4 que citam `test_regras_e_raiz_sao_calculadas_uma_vez_por_decisao` não mudaram.
- Guardas de `hooks/_comum.py` (heredoc-rapido-p2.json): a condição de `sem_marcas` (:34) e o dono do operador (:63) morrem só com `test_fixtures_fatia_1`. A guarda do `MARCAS` (:73) sobrevive ao teste unitário sozinho, então quem a mata no CI é a fatia 1. A marca entre espaços, a marca com `=` e a leitura `sem_marcas=""` (:13, :24, :53) sobrevivem à fatia 1 sozinha, mas morrem com o teste unitário que a própria spec cita junto. A fatia é redundante ali, e a spec continua matando.
- Devcontainer (v047-ambiente-sobrevive-1.json:12,22,32): o postStart clonando o work tree morre com `test_poststart_roda_so_a_main_do_remoto_nunca_o_ref_local_forjado`. O `remoteEnv` com o GH_TOKEN do dono, no devcontainer do Forge e no do modelo, morre com `test_devcontainer_prepara_sozinho_sem_rodar_o_work_tree`. Esse teste recusa `remoteEnv` e `containerEnv` nos dois arquivos (tests/test_forge.py:2048-2052), então a falha vem da guarda certa e não de um erro de leitura.
- CI do Revisar-sha (run 50394606876, head 70bc4fdc, concluído com sucesso): os jobs `mutação (specs do diff)` dão `morreu` em 11, 6 e 11 mutantes das três specs, e nenhum sobrevive.
- `forge-mutante --conferir --todas` no head não acusa mais nenhuma das três specs. As linhas que restam (por exemplo `k164-mesma-base.json`, que ainda cita `Hooks.test_fixtures`) são de outras specs, fora desta etapa.

Fragilidade, sem caminho de ataque: a fatia vem de `i % FATIAS_DE_FIXTURES` sobre as fixtures ordenadas (tests/test_hooks.py:763). Uma fixture nova pode tirar da fatia citada a fixture que mata o mutante, e a spec passaria a apontar a fatia errada sem falhar no `--conferir`. A guarda do hook continua coberta pela suíte inteira, que roda todas as fatias. O que perde precisão é só a atribuição na spec. Concordo com o A1 (recomendado) do parecer de review, que vira cartão: teste de fixtures por nome, no padrão de `test_fixtures_do_lote_furo_hook_a`. Não abro achado próprio, porque não é explorável: ninguém ganha nada com isso, e a suíte inteira e o job de mutação das specs tocadas seguem como portão.

- ci: 70bc4fdcf8bf03a24cf4b2e0e12999b4c114a51a verde

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas usadas: git, gh (leitura dos checks e logs do CI), `forge-mutante --conferir --todas` e sondas locais de mutação com a biblioteca padrão. A rodada local do `forge-mutante` com a spec não executou porque o semáforo da máquina recusou pela carga (load1/nproc acima do teto 0.75). No lugar dela valem as sondas manuais e o CI. Não houve varredura de segredo nem de dependência, porque o diff não tem código, dependência nem workflow.
