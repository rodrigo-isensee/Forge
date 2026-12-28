---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-rede-sem-http-da-copia
commit: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: v049 E1.4291, revalidação da leitura de rede (PR 1902)

Delta julgado: `f1a10286d69bce5bc90989b45b9badd06f917754..8fb7ed7ec40f2f2263dcac1e3906f3294e063dad` (`forge-check parecer delta`). Base do PR: `8ba91a49d5efc642403cbed43390a9b51f69afd5`. Ambiente local: Linux, git 2.53.0.

afrouxamento real: não. A chave numérica definida só na cópia continua sem valer: no lugar dela entra o padrão do git, e a leitura deixa de falhar. A chave sem valor passa a ter o sentido que o git lhe dá: a verificação do TLS gravada assim por quem roda fica ligada (antes desligava), e a da cópia segue por ser restrição. Outra chave que quem roda grave sem valor passa a ser lida como o git a lê, o que é respeitar a configuração dele. A leitura interna só ganha um aviso. No módulo de teste há só acréscimos.

- ci: 8fb7ed7ec40f2f2263dcac1e3906f3294e063dad verde
<!-- gh pr checks 1902 no head: tudo verde, fora os dois checks de espera (parecer e rótulo) -->

Os dois achados recomendados do parecer de `f1a10286` estão resolvidos neste head: a leitura interna avisa na falha, e a chave numérica só da cópia não derruba mais as leituras. Sem achado novo.

## Critério → teste → resultado

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Chave numérica só na cópia não derruba as três leituras | test_chave_inofensiva_da_copia_nao_quebra (onze chaves numéricas, nas três leituras) | chaves que o git 2.53 conhece e as três do 2.54 em diante | passou (local 2.53; as do 2.54, na suíte do CI) |
| A leitura interna avisa a chave e o próximo passo | test_certificado_que_so_a_copia_aceita | chave geral e chave por endereço | passou |
| Sem chave trocada, a leitura segue calada | test_certificado_que_so_a_copia_aceita (falha sem chave na cópia), test_chave_inofensiva_da_copia_nao_quebra (sucesso com chaves trocadas) | falha sem chave; sucesso com chave | passou |
| Chave sem valor segue o sentido do git | test_chave_do_usuario_sem_valor | de quem roda e da cópia | passou |

Permissões e acessibilidade: sem tela; `n/a`.

## Resultado real

- `python3 -m unittest tests.test_rede_sem_http_da_copia`: `Ran 14 tests in 42.211s`, `OK`.
- A suíte completa é a do CI do mesmo sha, não rodada aqui.

Vermelho antes do verde (`bin/forge-testes --vermelho f1a10286d69bce5bc90989b45b9badd06f917754 --modulos test_rede_sem_http_da_copia`), `rc=0`:

```
vermelho: base=f1a10286d69b head=8fb7ed7ec40f módulos=test_rede_sem_http_da_copia (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v049-rede-sem-http-da-copia.md, docs/qa/v049-rede-sem-http-da-copia.md, docs/reviews/v049-rede-sem-http-da-copia.md, docs/security/v049-rede-sem-http-da-copia.md
mantidos no HEAD: tests/mutantes/v049-rede-sem-http-da-copia-3.json, tests/test_rede_sem_http_da_copia.py
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_certificado_que_so_a_copia_aceita · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_chave_do_usuario_sem_valor · H=ok · B=falha · prova (asserção)
tests.test_rede_sem_http_da_copia.RedeSemHttpDaCopia.test_chave_inofensiva_da_copia_nao_quebra · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=3
```

Os 11 que passam na base são os casos anteriores ao delta.

Mutação: a do CI, por decisão do brief (não rodada aqui). Os seis jobs `mutação (specs do diff)` estão verdes no head, entre eles o de `tests/mutantes/v049-rede-sem-http-da-copia-3.json`, com os quatro mutantes novos.

`bin/forge-mutante --cobertura --base f1a10286d69bce5bc90989b45b9badd06f917754`: `rc=0`, as linhas de condição mudadas têm mutante declarado; o padrão das chaves numéricas, que não é condição, também tem o seu.
