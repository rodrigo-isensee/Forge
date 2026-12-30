---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-hook-git-limpo
commit: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, o hook de parecer lê o remoto pelo git comum (PR 1986, volta 2)

## Delta lido
`forge-check parecer delta docs/reviews/v052-hook-git-limpo.md`, intervalo 12486b454681..fa9f8e86566c: `bin/forge_pareceres.py`, o fragmento, as três specs de mutação e os dois módulos de teste.

- A2 (a parte do usuário nas formas ssh): resolvido. Nas duas formas ssh, o usuário passou a lista fechada de caracteres (`bin/forge_pareceres.py:24`). O separador depois do host agora depende da forma, e o host recusa mais caracteres.

## Parecer
Aprovado, sem achado novo.

- Expressão do endereço: comparei o que ela aceita com o host que o git usa de fato, em 1310 variações com ssh falso e proxy local, sem rede externa. Das 705 aceitas, nenhuma levou a outro host; as https com caractere de controle ou espaço são recusadas pelo próprio git, sem conexão.
- Quem mais a usa: `repositorio_do_remoto` só recusa mais. Em `origin_do_forge`, o endereço fora da forma conta como o do Forge, o lado mais restrito nos três usos.
- Tabela de endereços: 57 recusados e 28 aceitos, sem repetição, pelo hook inteiro. Cobre as seis formas recusadas e as seis bases aceitas, com os quatro finais, dos dois testes que substituiu. Prova mais que eles: nos recusados, confere que o ssh não foi chamado; nos aceitos por ssh, confere o host de destino.
- Spec `v049-g2-r2-remoto-https`: segue provando a recusa do endereço sem TLS. O trecho trocado é o mesmo, na linha nova, com o mesmo teste, e o job de mutação dela passou no CI.
- Campo `pedido` dessa spec: a troca é correta. O `forge-mutante` exige id de mutante único entre as specs do mesmo pedido, e outras specs com `pedido: v049` repetem o id desta. O valor novo é o nome do arquivo, como em outras specs do mesmo grupo. Não muda mutante, guarda nem teste.
- Mutantes novos e ajustados em `tests/mutantes/v052-hook-git-limpo.json` e `tests/mutantes/v052-hook-git-limpo-2.json` cobrem as guardas mudadas; os jobs de mutação do diff passaram no CI.

- afrouxamento real: não

Motivo: a expressão nova só recusa mais que a anterior, nos três pontos que a usam; nenhum teste perdeu caso e nenhum mutante saiu.

- ci: fa9f8e86566cfa03b4d3bc121c4c5e42f6c19984 verde

Pendentes no CI só os dois que esperam o parecer e o rótulo.

Rodado aqui: `python3 -m unittest -v tests.test_hook_parecer_git_limpo`, 14 testes, OK; `python3 -m unittest -v tests.test_forge_pareceres.RemotoDoPr`, 7 testes, OK. A suíte e a mutação são as do CI.
