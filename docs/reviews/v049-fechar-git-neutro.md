---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-fechar-git-neutro
commit: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049-fechar-git-neutro (E1.3892, PR 1721)

Diff da base `66bf0d27` ao head `8c0eb0ad`: `bin/forge-fechar`, o mapa do `bin/forge-testes`, testes, specs de mutação e fragmento do changelog.

## Achados
- A1 (bloqueante) bin/forge-fechar:171 · `conferir_envio` confere só a pasta de ganchos; os demais ajustes de gancho da config da cópia, que o git mais novo aceita, passam sem recusa nem troca. O texto do script e o changelog prometem os ganchos ativos no envio (R-VERIFY). Recusar todos eles, com teste e mutante.
- A2 (recomendado) bin/forge-fechar:640 · o `--dry-run` não diz que o envio será recusado: termina bem numa cópia em que a rodada real para no início. Avisar, sem mudar o código de saída.
- A3 (recomendado) bin/forge-fechar:216 · `git_ambiente` acumula achar o subcomando, conferir, montar o ambiente e trocar o argv, e põe `GIT_NO_LAZY_FETCH` em três ramos (duas vezes no push). Defini-lo uma vez, já que vale em todo git, e separar a troca das chaves numa função.

## Sondas
- S1 · push e commit pela função do script, pasta de ganchos do projeto e outro ajuste de gancho na config local · espera: recusa, rc 128, git não chamado · obtido: rc 0, git chamado e ajuste sem troca

## Parecer
**Reprovado**, só pelo A1. O resto do desenho está certo.

- **A1:** mesmo ponto do parecer de segurança, conferido aqui por sonda própria. A sonda prova o lado do script, em git 2.53.0; o efeito no git mais novo vem da documentação oficial do git, não de execução. Bloqueia porque a entrega já trata ganchos por config (linha 162), mas só uma das chaves. Correção: em `conferir_envio`, recusar qualquer chave da seção de ganchos em escopo da cópia, no molde do `conferir_rede`; a do usuário segue valendo.
- **A recusa vem antes de qualquer efeito?** Sim, no que é conferido. `conferir_rede fetch` roda antes da primeira busca, também no `--dry-run`; `conferir_envio push` roda antes do passo 1 e do log, depois só da busca da `origin/develop`. Cada push, commit, merge, busca e leitura das branches confere de novo antes de chamar o git. Leitura que falha recusa.
- **A mensagem diz como corrigir?** Sim: as três dão o comando que mostra a origem do valor e o que fazer com ele, e a de rede mostra só o nome das chaves.
- **Afrouxamento real: não.** Em relação à base só entram recusas e neutralizações; nenhum portão, check, parecer ou gancho sai. O `status` deixa de ver mudança não commitada dentro de repositório aninhado, mas ainda acusa o commit novo dele; o clone com submódulo segue preso na limpeza (teste `CloneDoAgente`).
- **Uso normal:** a config da cópia principal e a de um clone do `forge-copia` têm a forma aceita (pasta de ganchos, chaves de rede e destino).
- **Submódulo:** sondei as opções de envio e de busca que entram em submódulo; com a função do script, nenhuma entrou. O controle com o git comum foi lido só no modo `check` do envio, que lá recusa.

Suíte: CI do head verde, com as 7 specs de mutação, fora a `bateria`, que espera o parecer. Aqui, `tests.test_fechar_git_neutro`: 43 testes OK; `shellcheck -S warning bin/forge-fechar` sem achado.
- ci: 8c0eb0ad9fdbcb2ff6c6500e7219c09d286aa31b verde
