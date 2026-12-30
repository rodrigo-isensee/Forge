---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 3b0f5b485108a91ce94ef31fc07adb370af1596a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052 E900.1003 (PR 1995), etapa E900.1025

## Parecer
Aprovado, sem achado. Revalidação: delta lido `113d408da..3b0f5b485` (script +8/-3, testes, spec de mutação e changelog). O que veio antes foi aprovado em 113d408da (etapa E900.1012) e não foi relido.

- **Filtro `AMT`:** o parecer que era link ou submódulo e vira arquivo entra na lista e é conferido; antes, ficava fora.
- **Recusa de link e submódulo:** vale para arquivo novo, alterado ou que muda de tipo, e a mensagem diz o arquivo e o que fazer. Arquivo comum e executável passam, também com colchete, asterisco ou dois-pontos no nome (repositório descartável).
- **Link novo para documento livre em `docs/security` e `docs/devops`:** aceitável. O conteúdo que o git guarda no link é só o destino, e a promoção não teria o que conferir. A `develop` não tem link nem submódulo nessas pastas, e a saída é simples: pôr o próprio arquivo no lugar.
- **Mensagem do fragmento, além do pedido:** certa, também para nome comum. A essa altura a versão já está no manifesto e, com a entrada no `CHANGELOG.md`, `release <versão> <data>` recusa (código 1) e `release --anexar <versão>` junta o fragmento (código 0), os dois reproduzidos. Sem a entrada, a promoção já lista esse problema ao lado.
- **A1 da rodada anterior:** resolvido. Com `.MD`, a mensagem pede antes a troca da extensão, e um teste segue a mensagem até a promoção passar.
- **Nomes comuns:** a conferência de pareceres e a de versão, em 113d408da e neste head, deram a mesma saída e o mesmo código sobre a `develop` e a `homolog` reais (48 pareceres, só leitura, sem versão nova: a parte do changelog fica com os testes).
- **Testes:** cada guarda nova tem teste do ramo de falha e mutante declarado; a mutação do diff está verde no CI.

afrouxamento real: não. A lista de pareceres só cresce, link e submódulo passam a parar, e na recusa do fragmento só muda o texto: ela para nos mesmos casos.

Rodado aqui: `tests.test_promover_nome_com_acento` (12 testes), `tests.test_promover_homolog` (92) e `tests.test_testes_tocados` (256, 1 pulado), OK. A suíte e a mutação são as do CI.

- ci: 3b0f5b485108a91ce94ef31fc07adb370af1596a verde
