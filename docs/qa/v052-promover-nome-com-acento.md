---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 3b0f5b485108a91ce94ef31fc07adb370af1596a
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 2
data: 2026-12-30
---
# QA: v052, etapa E900.1026 (PR 1995)

Revalidação do delta `113d408da4bf213ba2c74af4ee2f36a49eda1bf0..3b0f5b485108a91ce94ef31fc07adb370af1596a`, o que `forge-check parecer delta` lista no domínio do QA. Base da entrega `d46c45daec07da909b47ef1f24f0229377bbc6d6`.

afrouxamento real: não. Nos casos de parecer comparados, o head não passa em nenhum em que a base da entrega ou a versão aprovada paravam. A mudança acrescenta à conta a troca de tipo, para no que não é arquivo comum e troca o texto do comando do fragmento, sem tirar recusa.

- ci: 3b0f5b485108a91ce94ef31fc07adb370af1596a verde

Os achados da rodada anterior (troca de tipo fora da lista e remédio do fragmento com extensão em maiúsculas) estão resolvidos por este delta; sobre o segundo, ver A1.

## Achados

- A1 (recomendado) scripts/promover-homolog.py:284 · fragmento `.MD` já presente no commit do parecer da release: feito o que a mensagem manda, o fragmento sai, mas a promoção pede novo parecer da release; com `.md` não pede. Com o novo parecer, passa (baixo).
- A2 (recomendado) scripts/promover-homolog.py:286 · sem a entrada da versão no CHANGELOG e com fragmento pendente, o comando citado recusa e o que ele indica também; escrita a entrada, resolve. O comando anterior também não resolvia (baixo).

## Plano e resultado
Repositório, casa, remoto e `gh` descartáveis; base da entrega, versão aprovada e head lado a lado, cada uma com as próprias ferramentas, nos três modos. Nenhuma promoção real.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Troca de tipo com parecer reprovado para | link ou submódulo que vira arquivo reprovado, nas quatro pastas | tipo do arquivo | passou: head para nos três modos; as duas anteriores passavam |
| Parecer que deixa de ser arquivo comum para | arquivo aprovado, reprovado ou livre que vira link ou submódulo; um que vira o outro, nas quatro pastas | tipo do arquivo | passou, salvo o texto livre das pastas livres (linha seguinte) |
| Troca de tipo que deve passar | link ou submódulo que vira aprovado (quatro pastas) ou texto livre (`docs/security`, `docs/devops`) | sem parada indevida | passou |
| Link ou submódulo novo ou alterado | link com outro destino, submódulo com outro commit, submódulo novo de commit presente, em `docs/qa` e `docs/devops` | pasta livre e estrita | passou: head para |
| Link já na `homolog`, sem mudança, ou apagado | os dois casos, em `docs/qa` e `docs/devops` | fora da leva | passou |
| Controle: parecer aprovado comum | novo e modificado, nas quatro pastas | sem parada indevida | passou |
| Controle: documento livre comum | novo e modificado, `docs/security` e `docs/devops` | pasta livre | passou |
| Controle: nomes especiais aprovados | acento, espaço, aspas, barra, controles, byte fora do UTF-8, `.MD`, curingas, dois-pontos, hífen, emoji, `core.quotePath=false` | leitura do tipo pelo nome | passou |
| Modo executável | novo e só mudança de modo, aprovado e reprovado | arquivo comum | passou: igual nas três |
| Controle: fragmento em dia | release sem fragmento; só `README.md` | sem parada indevida | passou |
| Seguir a mensagem do fragmento, nome comum | obedecer e promover de novo | comando citado | passou; o comando da versão aprovada falhava por uso |
| Seguir a mensagem, extensão maiúscula | `.MD`, `.Md` com acento, espaço, junto de `.md`; chegado antes e depois do parecer da release | comando citado | o fragmento é juntado; chegado depois do parecer, promove; presente no parecer, ver A1 |
| `a.md` e `a.MD` ao mesmo tempo | `git mv` da mensagem | nome em conflito | o `git mv` recusa porque o destino existe; é preciso escolher outro nome |
| Versão sem entrada no CHANGELOG | dois problemas juntos | ordem do remédio | ver A2 |

## Provas
`python3 -m unittest -q tests.test_promover_homolog` no head: 92 testes, OK.

Vermelho antes do verde dos testes novos: não rodei `bin/forge-testes --vermelho`, porque o brief limita a rodada local a `tests/test_promover_homolog.py` e os testes novos estão em outro módulo. O comportamento que eles guardam foi visto falhando na versão aprovada pelo lado a lado (troca de tipo, link em pasta livre e comando do fragmento).

Mutação: não rodei à mão. O check `mutação (specs do diff)` do head, com a spec `tests/mutantes/v052-promover-nome-com-acento.json`, está em pass. `bin/forge-mutante --cobertura --base 113d408da4bf213ba2c74af4ee2f36a49eda1bf0`: as duas linhas de guarda mudadas têm mutante declarado.

CI do head (`gh pr checks 1995`): suíte, instalação, mutação e catraca em pass; pendente só o check que espera o parecer.

Suíte inteira não rodada à mão. Acessibilidade: n/a.
