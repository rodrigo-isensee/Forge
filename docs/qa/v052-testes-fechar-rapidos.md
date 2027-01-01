---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-fechar-rapidos
commit: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-31
---
# QA: v052, testes do forge-fechar mais rápidos (PR 2064, E900.1548)

- ci: 3f1fb20aec6fabfb274ee6e4e71c65bd60962170 verde
Lido em `gh pr checks` com o head do PR igual a esse sha: pendentes só os checks e status que esperam o parecer.

afrouxamento real: não. O diff muda testes, o apoio deles, a spec de mutantes e o fragmento de changelog; o `forge-fechar` não muda, e os testes das duas classes alteradas têm os mesmos nomes e corpos da base (só o `setUp` mudou).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Mesmos nomes de teste e asserções da base | comparação por AST com a base: 115 e 77 testes | só os dois `setUp` diferem | passou |
| Um teste não muda o modelo que outro lê | 192 testes dos dois módulos em ordem embaralhada, com o retrato de cada modelo antes e depois | 2 modelos, nenhum mudado | passou |
| A cópia não fica presa ao modelo | sondas S1 e S2 | caminho, link e integridade | passou |
| Apoio novo provado | vermelho contra a base e 14 mutantes | modelo, chave e cópia | passou |
| Mutantes antigos, por amostra | duas guardas de uma spec antiga do ensaio, mais a spec do reflog | amostra curta do lado que usa a base mudada | passou, com o limite abaixo |

## Vermelho antes do verde
`bin/forge-testes --vermelho f0d7b8e32def26dffdaa44ca5cc6c5bbec06f827 --modulos test_apoio_forge_fechar_rapido`

    vermelho: base=f0d7b8e32def head=3f1fb20aec6f módulos=test_apoio_forge_fechar_rapido (restrito por --modulos)
    revertidos à base: changelog.d/v052-testes-fechar-rapidos.md, tests/apoio_forge_fechar_rapido.py
    mantidos no HEAD: tests/mutantes/v052-testes-fechar-rapidos.json, tests/test_apoio_forge_fechar_rapido.py, tests/test_fechar.py, tests/test_fechar_automatico.py
    contagem: prova (API ausente)=16

Os 16 saíram com H=ok e B=erro. O apoio é novo, então a falha na base é a ausência dele; a prova de cada guarda é a mutação.

## Mutantes
`bin/forge-mutante tests/mutantes/v052-testes-fechar-rapidos.json`, rev=3f1fb20aec6f, 14 de 14 mortos, um em cada ponto:
`tests/apoio_forge_fechar_rapido.py` linhas 26, 53, 60, 64, 68, 70, 72, 41, 52, 36, 39, 41, 38 e 39 (as duas últimas por erro do teste sob o mutante, com o controle verde). `--cobertura --base f0d7b8e32def26dffdaa44ca5cc6c5bbec06f827` mostrou as condições mudadas como cobertas.

Amostra antiga:
- `tests/mutantes/v0481-fechar-dryrun-branch.json`, dois mutantes: `morreu · bin/forge-fechar:2750` e `morreu · bin/forge-fechar:2811`.
- `tests/mutantes/v052-fechar-limpar-reflog-5.json`, uma tentativa, 8 de 8 mortos em `bin/forge-fechar` (linhas 1151 a 1160). Os testes dela não usam a base mudada.

Não verificado: amostras de `lote-fechar2-4`, `v049-mescla-automatica-c1`, `v052-mescla-automatica` e `v052-mescla-le-protecoes` ficaram sem veredito. As duas últimas foram recusadas por CPU do container; nas duas primeiras a saída filtrada não trouxe veredito. Não houve nova tentativa. O lado automático fica coberto pela rodada embaralhada e pelo CI.

## Sondas
- S1 · arquivos do `proj` e do remoto copiados no ambiente automático · espera: sem caminho do modelo em texto claro e sem arquivo com mais de um link · obtido: nenhum dos dois
- S2 · `status`, `origin` e `fsck` na cópia · espera: limpo, remoto próprio e íntegro · obtido: igual ao esperado

## Acessibilidade e permissões
Não se aplicam: o diff não tem tela nem muda permissão.
