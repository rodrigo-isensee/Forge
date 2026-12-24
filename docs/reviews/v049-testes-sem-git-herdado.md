---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-sem-git-herdado
commit: f93329197968f9f4a747e721bff63bcef5a5663e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (E1.3499, PR 1693)

## Parecer
Aprovado, sem achados. `sem_manutencao` passa a tirar as variáveis de repositório do git herdadas de quem roda a suíte. É um comportamento só, dentro do teto do H1, e faz o que a etapa pede.

- ci: f93329197968f9f4a747e721bff63bcef5a5663e verde

Run 51441900443: suíte em 10 partes, instalação e mutação da spec do diff verdes.

## Perguntas do brief
1. **A lista bate com a do git instalado?** Sim. No git 2.53.0, `git rev-parse --local-env-vars` traz 15 nomes. Fora `GIT_CONFIG_PARAMETERS` e `GIT_CONFIG_COUNT`, são 13, todos em `REPOSITORIO`; o 14.º é `GIT_NAMESPACE`, que o git não lista.
2. **O teste que a compara cai se faltar um?** Sim. Tirei um nome por vez de `REPOSITORIO` em memória, e `test_lista_cobre_a_do_git_fora_a_configuracao` reprovou nas 14 vezes. Nome novo num git futuro também reprova.
3. **O valor definido pelo teste depois da carga continua?** Sim, pelo `os.environ` e pelo `env` passado, com e sem valor herdado, e também quando é vazio e nada foi herdado. Há teste e mutante para isso.
4. **O valor igual ao herdado, que se perde, é aceitável?** Sim. Pela leitura das definições de `GIT_*` em `tests/*.py`, os valores são caminhos de pasta temporária ou inexistentes, que não coincidem na prática com o de um hook. Distinguir os dois casos exigiria marcar a origem de cada valor, sem ganho visto. O limite está declarado no PR.

## Afrouxamento
Há afrouxamento real: não. Nenhuma regra, trava, asserção ou teto mudou; o diff acrescenta limpeza de ambiente, 10 testes e 5 mutantes.

## O que foi executado
- `python3 -m unittest tests.test_ambiente_git`: 33 testes, OK.
- `RepositorioHerdado` e `SemManutencao` com `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` e `GIT_PREFIX` herdados e apontados a uma isca: 14 testes, OK, e a isca ficou igual byte a byte.
- A suíte inteira e a mutação não foram refeitas aqui: valem as do CI.

## Limite conhecido
Chamada a `git` que não passa por `sem_manutencao` segue herdando o ambiente; o PR a declara como outra fatia do cartão.
