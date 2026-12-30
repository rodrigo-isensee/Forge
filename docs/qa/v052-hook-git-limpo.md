---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-30
---
# QA: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, E900.996, volta 2)

Aprovado. O A2 da volta anterior está resolvido: o hook inteiro só aceitou endereço que leva ao repositório do projeto, nas formas da tabela e nas que ela não lista.

afrouxamento real: não. Sobre o head anterior, o que o endereço aceita ficou um subconjunto, com a mesma leitura de host, dono e repositório. Os dois testes trocados pela tabela mantêm os casos que cobriam, e as specs de mutação só ganharam guardas ou foram ajustadas à forma nova.

- ci: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984 verde

## Delta testado
`forge-check parecer delta docs/qa/v052-hook-git-limpo.md`, intervalo 12486b454681..fa9f8e86566c: `bin/forge_pareceres.py`, o fragmento, três specs de mutação e dois módulos de teste.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O hook só aceita endereço que leva ao repositório do projeto | CT-14, CT-15, CT-16 | parte do usuário, host, separador e caminho | passou (A2 resolvido) |
| Formas legítimas seguem aceitas, em https e ssh, com e sem usuário | CT-14, CT-15 | com e sem usuário, com e sem `.git` e barra final | passou |
| Os outros pontos que usam a mesma expressão seguem aceitando o legítimo | CT-17 | publicação de parecer e reconhecimento do repositório do Forge | passou |
| Nenhum controle fica mais fraco | CT-18 | forma aceita antes e agora | passou |

## Cenários e resultado real
Casa, repositório, remoto e `gh` descartáveis, `ssh` falso e proxy local: nenhum endereço de sonda saiu para a rede. O `ssh -G` (sem conectar) conferiu o host que o OpenSSH leria dos argumentos recebidos.

| CT | Cenário | Resultado |
|---|---|---|
| CT-14 | tabela do autor refeita pelo hook inteiro: 57 recusadas e 28 legítimas | as 57 recusam pelo origin, sem chamar o ssh; 16 legítimas ssh passam com o host certo; 12 https chegam só ao host certo na porta 443. No head anterior, 31 das 57 não recusavam pelo origin |
| CT-15 | 82 formas fora da tabela (usuário, host, separador, caminho, maiúsculas, espaço nas pontas, letras fora do ASCII) e 32 legítimas a mais | 74 recusam pelo origin; 4 falham na leitura, sem falar com host; 4 passam e chegam ao host certo (espaço no fim e letra fora do ASCII que vira letra comum em minúsculas). As 32 legítimas passam |
| CT-16 | 44 formas https com a parte do usuário fora do comum | todas recusam na leitura fechada; o proxy local só viu o host certo na porta 443, ou nenhum pedido |
| CT-17 | 52 endereços legítimos de projeto (GitHub e outros hosts) na publicação de parecer e no reconhecimento do repositório do Forge | mesmos host, dono e repositório do head anterior; o repositório do Forge segue reconhecido; fora da forma, a publicação recusa e o reconhecimento falha fechado |
| CT-18 | 1.500.000 endereços gerados, expressão nova contra a anterior | 113.268 aceitos pela nova; nenhum fora da anterior ou lido como outro repositório |

- `python3 -m unittest tests.test_hook_parecer_git_limpo`: `Ran 14 tests`, `OK`. O `test_forge_pareceres` e a mutação são os do CI do head, verdes.
- Cobertura dos mutantes: `bin/forge-mutante --cobertura --base 12486b454681` saiu com 0.

Vermelho antes do verde, contra o head da volta anterior:

```
vermelho: base=12486b454681 head=fa9f8e86566c módulos=test_hook_parecer_git_limpo (restrito por --modulos)
revertidos à base: bin/forge_pareceres.py, changelog.d/v052-hook-git-limpo.md, docs/qa/v052-hook-git-limpo.md, docs/reviews/v052-hook-git-limpo.md, docs/security/v052-hook-git-limpo.md
tests.test_hook_parecer_git_limpo.EnderecoLido.test_tabela_de_enderecos · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=13; prova (asserção)=1
```

Os 13 que passam na base guardam o que já valia.
