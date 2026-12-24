---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-testes-chamada-sem-git-herdado
commit: 81dec581a4384572656563a3302285dc85d0376e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049, quatro chamadas a ferramenta sem o `GIT_*` herdado (E1.3599, PR 1711)

## Achados
- A1 (recomendado) tests/test_ambiente_git.py:302 · A lista cita quatro testes pelo nome: chamada nova sem `env=` passa. Restam outras: com `GIT_DIR` de uma isca, 2 dos 17 testes de `tests/test_conferir_release.py` falham (chamada na linha 73). Próxima fatia: limpar as restantes e exigir `env=` por leitura estática.

## Parecer
Aprovado. O diff faz o que a etapa pede: as quatro chamadas passam `env=sem_git_herdado()`, o ponto único que já existia, sem mudar nenhum assert. Só teste e fragmento; nenhuma linha de produção.

**O que foi conferido**
- Verde no head: `RepositorioHerdado` e os quatro módulos tocados, 64 testes, OK.
- Vermelho sem a correção: com os quatro arquivos de volta à base, os quatro subtestes do teste novo falham, cada um por ter recebido o `GIT_DIR` da isca. O teste não passa por vazio: se a ferramenta não for chamada, o conjunto observado fica vazio e difere do esperado; se o teste citado mudar de nome, o código de saída acusa.

**A mudança é preventiva: vale o código a mais?** Sim. Nos quatro arquivos são quatro argumentos e os imports do helper. O teste novo (28 linhas) é a parte maior, e se paga porque é o que falha se um dos quatro `env=` sair. O ganho é o teste não depender da limpeza que a ferramenta faz por dentro. O risco da classe é real em outra chamada do repositório, como mostra o A1.

**O teste cita as quatro chamadas pelo nome: basta?** Para esta etapa, sim: o escopo são essas quatro, e o PR declara o limite. Para fechar o cartão TESTE-HERDA-GIT-DO-AMBIENTE, não. Uma leitura por ast achou 28 chamadas de `subprocess` com `sys.executable` e sem `env=`, em 23 arquivos de `tests/`; parte só sobe processo auxiliar, parte roda ferramenta do Forge. A de `tests/test_conferir_release.py:73` é anterior a este diff e lê mesmo o repositório herdado, por isso não bloqueia aqui. A leitura estática que já existe em `tests/test_ambiente_git.py` cobre só a chamada direta a `git` e é o lugar natural da regra; ligá-la agora deixaria a suíte vermelha até as restantes serem limpas.

**Afrouxamento real: não.** Nenhum assert, trava, exceção ou invariante saiu ou ficou mais permissivo; o diff só acrescenta um teste e restringe o ambiente das quatro chamadas.

- ci: 81dec581a4384572656563a3302285dc85d0376e verde
