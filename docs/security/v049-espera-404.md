---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-espera-404
commit: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049-espera-404 (PR 1178, E1.193)

Gatilhos: workflow do CI com `workflow_run` e `statuses: write` (`.github/workflows/espera.yml`), controle do Forge (skill `esperar-estado`).

- ci: b5fa5f2246a10b4b3b4d07a5b91fd46bbecba72a verde
- `catraca (conferência)` está vermelha só pelo rótulo `afrouxa-regra` do dono, que vem depois das revisões. Ela dá dois motivos: a mudança em `.github/workflows/espera.yml` e o teste `LacoDoPr.test_pr_recem_aberto_sem_checks_e_pendente` renomeado. O teste novo (`tests/test_esperar_estado.py:116`) mantém as três garantias do antigo: `no checks reported` é pendente, `MERGED` encerra e `X fail` dá `checks:1`. Só troca o `fim=teto` por `fim=sem-ci` depois de 4 voltas, que é o objetivo do item.
- rodado aqui: `tests.test_espera_amarela` e `tests.test_esperar_estado` (37 testes, OK); `forge-mutante tests/mutantes/v049-espera-404.json` com carga 5,3: M1 a M6 morreram.

## O que foi conferido
- **O 404 permanente nunca dá verde falso** (`.github/workflows/espera.yml:63-71`): `ler` tenta 3 vezes só quando o erro traz `HTTP 404` (linha 67). Outro erro sai na hora com `return 1`, e o 404 que persiste também cai no `return 1` (linha 70). As duas leituras (jobs, linha 72; status, linha 78) saem com `exit 1` antes do POST (linha 85). Nada é gravado sem a leitura. Provas: `test_404_que_persiste_e_vermelho_depois_de_3_leituras_e_nunca_grava` (com `nenhum` e com `pending`), `test_erro_que_nao_e_404_nao_tem_nova_tentativa` e os mutantes M1 a M3. Se a mensagem do cliente da API mudar e não trouxer mais `HTTP 404`, a falha continua fechada: ela só perde a nova tentativa.
- **Dado do evento só por `env:`** (linhas 46-52): o `run:` (linhas 53-85) não tem nenhuma expressão `${{ }}`. A função recebe `"$@"` entre aspas e o filtro de status lê `env.CONTEXTO`. Nenhum campo do evento vira código de shell nem de filtro.
- **Permissões iguais às da base**: `contents: read` no topo e `actions: read` com `statuses: write` no job (linhas 31-43). O diff não toca nessas linhas, nem no `if` de origem e de ator (linha 38), nem no gatilho (linhas 21-24). Continua sem checkout e sem código do PR.
- **Tempo de máquina**: no pior caso, 2 leituras × 2 pausas de 5 s, ou seja 20 s, abaixo do `timeout-minutes: 5`. A asserção de laço do teste aceita só `for t in 1 2 3` e `sleep 5`, o que impede um laço de espera disfarçado.
- **Skill `esperar-estado`** (`skills/esperar-estado/SKILL.md:22`, `envio-longo.md:43`): o laço roda na máquina do agente e não tem fronteira de confiança nova. `fim=sem-ci` sai com 0 e a tabela manda ler `gh run list`, então ninguém lê esse fim como PR verde.

## Riscos aceitos e ferramentas
Nenhum risco aceito. O arquivo temporário de `ler` não é apagado: o runner é efêmero e a saída de erro da API não tem segredo, então não há caminho de ataque.
Ferramentas: leitura do diff, `gh pr checks` e `gh run view` (motivo da catraca), testes e mutantes do item. Faltaram no ambiente o linter de workflow e o auditor de workflow (lacuna; o CI segue com as guardas de `tests/test_espera_amarela.py`).
