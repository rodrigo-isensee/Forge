---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-log-check-sem-tmpdir
commit: 2796d06dec57fa2919f2d37ec79d4457f73c3591
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052 (SIMPLIFICA-FECHAR, PR 1942)

Etapa E900.686, base 369936645a0b. Primeira rodada, lista completa, sem achados. A etapa do autor é E900.682.

- ci: 2796d06dec57fa2919f2d37ec79d4457f73c3591 verde

## Parecer
Aprovado. Os testes do registro de checks passam com e sem `TMPDIR`, e continuam acusando a falha que acusavam antes.

afrouxamento real: não. O `mktemp` falso só escolhe a pasta e chama o `mktemp` de verdade, com os mesmos argumentos e o mesmo código de saída; nenhum teste, asserção ou valor esperado sai, e o `bin/forge-fechar` não muda.

**O que mudou.** Só `tests/test_fechar_log_check.py` e o fragmento em `changelog.d/`. O falso, que já existia dentro de um teste, vira o método `mktemp_falso` e passa a ser montado no `setUp` da classe. O teste da pasta com espaço e aspa chama o método com a pasta dele, com as mesmas aspas de antes. O único `assert` que aparece no diff (`assertIsNotNone(real)`) foi movido para o método e agora roda em todos os testes.

**Medido na cópia de revisão, com `/tmp` só de leitura:**

| Versão do teste | Ambiente | Resultado |
|---|---|---|
| base | sem `TMPDIR` | 3 falhas em 12, as três citadas no PR |
| head | sem `TMPDIR` | 12 verdes |
| head | com `TMPDIR` | 12 verdes |

**O falso esconde falha?** Estraguei o `mktemp` do passo 1 em `bin/forge-fechar` de duas formas, com `TMPDIR` definido, e restaurei a árvore depois:

- `mktemp` com modelo numa pasta que não existe: a base e o head falham nos mesmos 6 testes, com o erro do `mktemp` real na saída.
- o script troca o próprio `TMPDIR` por uma pasta que não existe: o head falha em 2 testes, os que conferem o prefixo `XDG_CACHE_HOME`. Não rodei a base neste caso. Aqui o falso protege o `mktemp` do passo 1, e quem acusa é a dica impressa; hoje o script não altera `TMPDIR`.

O `mktemp` do arquivo de log recebe o caminho inteiro da pasta do log, por isso o `TMPDIR` do falso não o alcança.

**Regras de leitura do `praticas.md`:** nomes, tamanho e duplicação sem apontamento (o diff tira uma cópia em vez de criar outra); um commit, em Conventional Commits; `R-NEUTRO` e `R-CUSTO` sem apontamento. Segurança fica com o parecer próprio (`R-SEGURANCA`).

**Suíte e mutação:** são as do CI do head; não as refiz. Os outros arquivos de teste do `forge-fechar` não foram rodados sem `TMPDIR`, como o PR já declara.
