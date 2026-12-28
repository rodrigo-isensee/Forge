---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ferramenta-sem-git-herdado
commit: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4171 (PR 1846)

Aprovado, sem achado. Tirar as variáveis de repositório do git na carga dos testes fecha a gravação no repositório de quem chama e não esconde controle nenhum.

Gatilhos: isolamento do git nos testes de controle (`tests/ambiente_git.py`, `tests/__init__.py`).

afrouxamento real: não. A retirada passou de cada `sem_manutencao()` para a carga do módulo e alcança mais chamadas, não menos. Nenhuma asserção ou guarda saiu sem substituta, e a variável que um teste define como ataque continua chegando ao controle.

- ci: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4 verde

## Achados

## Sondas

## Ataques conferidos
**1. Teste que ainda herda e grava no repositório de quem chamou.** Fechado nos caminhos que o Forge usa.
- Modo dirigido: `tests/__init__.py:5` carrega a limpeza antes de qualquer módulo.
- Suíte inteira e em partes: `estado_da_arvore` carrega o `guarda_git`, e com ele a limpeza, antes de `lancar` copiar o ambiente (`scripts/suite-paralela.py:976` e `:652`; `scripts/suite-partes.py:493`). O `--duas-partes` repassa o ambiente original aos filhos, mas cada filho passa por essa mesma ordem.
- Envio: `.githooks/pre-push:207` continua com o `unset` próprio, sem mudança neste PR.
- O teste novo faz o commit sem `env=` com cinco variáveis herdadas, uma por vez (`GIT_DIR`, `GIT_INDEX_FILE`, `GIT_WORK_TREE`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`), e compara a isca byte a byte.

**2. Módulo novo sem a proteção.** Não passa sem proteção no modo dirigido nem na suíte, porque quem limpa é o pacote ou o processo pai, não o módulo. A conferência por módulo devolve o `GIT_DIR` antes de cada carga, então o módulo anterior não limpa pelo seguinte. Ela confere só o `GIT_DIR`; as outras variáveis saem no mesmo laço, e outro teste confere a lista inteira.
Resta o módulo rodado à mão, direto pelo arquivo ou por descoberta com filtro: pela leitura dos imports, 118 módulos `test_*` não carregam a limpeza por conta própria. O corpo do PR declara esse limite. Não achei hook, script ou workflow que rode um módulo solto assim, o caso já existia antes do PR, e exige rodar o teste à mão com a variável exportada.

**3. Teste de controle que passa sem exercer o controle.** Não encontrei. O risco seria a limpeza rodar de novo depois de o teste definir o ataque.
- Nenhum teste carrega `ambiente_git` ou `guarda_git` dentro de função; as cargas são todas no topo do módulo.
- Os testes que põem `GIT_DIR` como ataque o fazem depois da carga, por troca temporária do ambiente ou por `env=` explícito, e o valor chega à ferramenta.
- Aqui o PR melhora a prova: antes, um ataque com valor igual ao herdado era descontado por `sem_manutencao()`; agora fica.
- Os três mutantes realinhados cobrem a retirada e a permanência do valor definido pelo teste, inclusive o vazio; a mutação está verde no CI.

## As `GIT_CONFIG_*` que continuam herdadas
Não são risco real aqui. Sonda em pasta descartável, com a configuração herdada por `GIT_CONFIG_PARAMETERS`:

| Chave herdada | Commit no repositório do teste | Isca | Efeito |
|---|---|---|---|
| `core.worktree` | sim | intacta | nenhum |
| `core.hooksPath` | sim | intacta | o gancho apontado roda no commit do teste, com `sem_manutencao()` ou sem `env=`; com `sem_git_herdado()`, não roda |

O segundo caso não dá ganho a ninguém: quem define a variável já executa comandos como o mesmo usuário. O efeito é de estabilidade do teste, é anterior ao PR e está declarado no corpo dele.

## Riscos aceitos e ferramentas
Nenhum risco aceito. CI lido no commit revisado: suíte (10 partes), instalação, catraca e as duas pernas de mutação verdes; pendente, só o status que espera os pareceres. Rodei aqui só `tests/test_ambiente_git.py`: 37 testes, todos verdes. Não rodei varredura de segredos; o diff, lido inteiro, não traz credencial.
