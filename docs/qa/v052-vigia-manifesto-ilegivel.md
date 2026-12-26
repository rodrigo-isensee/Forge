---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-manifesto-ilegivel
commit: a35a556272ccda51f74eff77e47ea2c5dcc6afc7
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-25
---
# QA: v052, PR 1792 (E900.297, parecer da E900.390)

Aprovado. No clone com manifesto de plugin que não se lê como objeto JSON, o vigia sai com `fim=erro` e código 2, onde a base dava `fim=verde` sem o piso do Forge. Manifesto válido, ausente e de outro plugin saem como antes. Ficam dois achados baixos.

afrouxamento real: não. Comparado com a develop, o que muda de resultado vai para erro ou, no caso do A2, fica sem saída; nenhum caso passou a dar verde e nenhuma asserção saiu.

- ci: a35a556272ccda51f74eff77e47ea2c5dcc6afc7 verde

## Achados
- A1 (recomendado) bin/forge-vigiar-ci:284 · A mensagem junta duas causas e não diz o que fazer: não mostra o caminho do manifesto nem qual das causas ocorreu (reproduzido: manifesto vazio dá a mesma linha do git sem resposta). Diga o caminho e a ação: consertar o JSON ou conferir o git.
- A2 (recomendado) bin/forge-vigiar-ci:172 · Manifesto que é pipe nomeado deixa o vigia preso na leitura, sem saída (reproduzido: nada em 15 s; a base saía com `fim=verde`). Caso raro, o git não versiona pipe. Ler só arquivo regular e tratar o resto como ilegível.

## Critério → teste → resultado
Sem especificação de UX nem contrato: os critérios são os da etapa E900.297 e das perguntas da E900.390.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: manifesto ilegível não vira piso vazio | CT-01 `test_manifesto_do_plugin_ilegivel_sai_erro_2` | JSON quebrado, lista, fora do UTF-8, pasta, atalho em laço | passou; falha na base |
| CA-1: leitura negada também é dúvida | CT-02 `test_manifesto_sem_permissao_de_leitura_nao_e_piso_vazio` | permissão (falha forjada) | passou; falha na base |
| CA-2: a saída de erro tem a causa escrita | CT-03 `test_piso_com_o_git_sem_resposta_sai_erro_2` | git ausente | passou; falha na base; o texto não diz a ação (A1) |
| CA-3: manifesto do Forge segue com o piso | CT-04 `test_piso_do_forge_com_o_ruleset_vazio_segura_o_verde` | cada um dos três ausente | passou |
| CA-4: ausente, outro plugin e fora de repositório seguem sem piso | CT-05 `test_piso_so_vale_no_clone_do_forge` | arquivo no lugar da pasta do manifesto | passou |

## Cenários e resultado real
Sondas com o `gh` falso dos testes, em repositórios de brinquedo, base `bf9f6ddcc` contra a cópia revisada. Ruleset e proteção vazios; a 1.ª leitura não traz o piso, a 2.ª traz.

| Manifesto | Base | Cabeça do PR |
|---|---|---|
| válido, do Forge | `fim=verde`, 0, na 2.ª leitura | igual |
| válido, de outro plugin | `fim=verde`, 0, na 1.ª | igual |
| ausente, ou pasta do manifesto vazia | `fim=verde`, 0, na 1.ª | igual |
| vazio, truncado, `null` ou com BOM | `fim=verde`, 0, na 1.ª | `fim=erro`, 2 |
| pipe nomeado | `fim=verde`, 0, na 1.ª | sem saída em 15 s (A2) |

Perguntas da etapa:
1. **Válido, ausente, de outro plugin e ilegível dão a saída certa?** Sim, na tabela acima; a exceção é o A2.
2. **A mensagem diz o que fazer?** Não. Diz que não dá para saber se a cópia é o Forge, sem o caminho nem a ação (A1). A lista de causas na skill já é o A2 do review, que confirmo sem repetir.
3. **Os mutantes cobrem cada condição?** Sim. `bin/forge-mutante --cobertura --base bf9f6ddcc` não apontou condição sem mutante, e as linhas de `except` têm os mutantes da leitura, do ausente e do ilegível.

## Vermelho antes do verde
`bin/forge-testes --vermelho bf9f6ddcc2a2f8241652b65944ec868614736f24 --modulos test_vigiar_ci` (linhas "não prova" omitidas):

```
vermelho: base=bf9f6ddcc2a2 head=ef9ed900f010 módulos=test_vigiar_ci (restrito por --modulos)
revertidos à base: bin/forge-vigiar-ci, changelog.d/v052-vigia-manifesto-ilegivel.md, docs/reviews/v052-vigia-manifesto-ilegivel.md, docs/security/v052-vigia-manifesto-ilegivel.md
mantidos no HEAD: tests/mutantes/v052-vigia-manifesto-ilegivel.json, tests/mutantes/v052-vigia-piso-do-forge.json, tests/test_vigiar_ci.py
tests.test_vigiar_ci.VigiarCi.test_manifesto_do_plugin_ilegivel_sai_erro_2 · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci.VigiarCi.test_manifesto_sem_permissao_de_leitura_nao_e_piso_vazio · H=ok · B=falha · prova (asserção)
tests.test_vigiar_ci.VigiarCi.test_piso_com_o_git_sem_resposta_sai_erro_2 · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=59; prova (asserção)=3
```

O `head` acima é o `commit:` revisado mais os dois commits de parecer.

## Mutantes
A rodada local não executou: `forge-mutante` recusou três vezes por "CPU estrangulada no cgroup". A prova é a do CI no `commit:` revisado, com os jobs `mutação (specs do diff)` das duas specs (`tests/mutantes/v052-vigia-manifesto-ilegivel.json` e `tests/mutantes/v052-vigia-piso-do-forge.json`) concluídos com sucesso.

Saída de `--cobertura`:

```
base=bf9f6ddcc2a2f8241652b65944ec868614736f24 mb=bf9f6ddcc2a2f8241652b65944ec868614736f24 rev=ef9ed900f0100f40e92977bbd714b27c366bbb43
spec editada · tests/mutantes/v052-vigia-piso-do-forge.json
coberta · bin/forge-vigiar-ci:169 · tests/mutantes/v052-vigia-piso-do-forge.json:M8 · declarado, não provado
coberta · bin/forge-vigiar-ci:178 · tests/mutantes/v052-vigia-manifesto-ilegivel.json:M3 · declarado, não provado
```

Acessibilidade e E2E não se aplicam: ferramenta de linha de comando, sem tela.
