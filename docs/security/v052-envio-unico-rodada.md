---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-envio-unico-rodada
commit: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, envio único por rodada (E900.1308, PR 2032)

**Veredito:** aprovado para a `develop`. Nenhum achado.

- afrouxamento real: não. As conferências antes do envio são as mesmas, e o código do `forge-check pr` não mudou; só mudaram textos e a linha impressa depois do envio.

Gatilhos: controles do Forge (`bin/forge-check` e `bin/forge-enviar-pareceres`).

- ci: 77dbcff253ae0f5eb7eaea2a137202cdc8a9b6d4 verde

## Achados

## Sondas

## O que foi conferido
- **A linha só sai depois do envio:** `bin/forge-enviar-pareceres:138-147` monta a linha depois do `git push` que termina sem erro; a falha vira recusa antes dela. Com o envio barrado pelo gancho local, com o envio recusado pelo remoto, com um parecer não publicado e com o texto trocado depois da publicação, o comando saiu com 1, a saída padrão ficou vazia e nenhuma linha apareceu.
- **O veredito é o publicado:** a linha usa o veredito do status conferido contra o comentário e o sha256 do texto, não um valor fixo. O reprovado sai como reprovado. Status e texto com vereditos diferentes: recusa, sem linha.
- **Origem dos campos da linha:** o tipo vem da pasta do documento, o caminho é um dos dois nomes aceitos, o commit é o que ficou na branch e o PR é um número conferido. Nenhum texto livre do cabeçalho do parecer entra nela.
- **Recusa do `parecer publicar`:** o caminho sugerido (`bin/forge-check:5241`) passa pelo `caminho_impresso`, que troca caractere de controle, de formato e separador de linha por espaço. Em 18 combinações (9 separadores ou sequências de controle, nos campos `pedido` e `tipo`), a saída teve sempre as 2 linhas esperadas, sem linha falsa nem caractere de controle, e nada foi publicado.
- **Prova do `pr --previo` no brief:** o texto aceita a saída 1 só no `reprovado` e só com a linha do veredito; para o aprovado segue a saída 0. O leitor da espera (`ESPERA`, `bin/forge-check:9386`) lê `rc=0` no texto novo, e a regra que decide o merge não foi tocada.
- **Conferências nos textos:** nenhuma saiu das skills nem do brief. O parecer sozinho agora também passa pela ferramenta, que confere antes de enviar; o envio à mão ficou restrito à junção recusada sem conserto, a pedido de quem fecha a rodada.

## CI e testes
No head revisado, a suíte, a bateria, a instalação, a conferência da catraca e a mutação da spec do diff terminaram verdes; pendente só o rótulo da catraca. Aqui rodaram `tests/test_pareceres_envio_unico.py` (39 testes), 7 testes tocados do publicar e do brief e as sondas próprias, em pasta descartável e sem rede, todos verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
