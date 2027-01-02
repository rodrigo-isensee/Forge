---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-termos-vizinho
commit: 72597da9dfbce49fbf9d12d5e0b7e4d3a6cf4c45
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052 (PR 2122)

Aprovado, sem achados. O diff é uma linha na montagem de `tests/test_publicar_termos.py` e um fragmento em `changelog.d/`. Nenhuma linha da ferramenta muda.

## Gatilhos
Gatilhos: nenhum

O teste alterado cobre um controle do Forge (a recusa de termo proibido no `parecer publicar`, R-NEUTRO), e por isso foi revisado.

## O que foi conferido
- **A lista e o detector seguem vindo da ferramenta temporária.** `termos_no_publicar` lê os dois por `PLUGIN` (`bin/forge-check:5316` e `bin/forge-check:5323`) a cada chamada, e a montagem troca `PLUGIN` depois da linha nova (`tests/test_publicar_termos.py:61` e `:62`). O módulo carregado antes, `forge_pareceres`, não lê a lista nem o detector.
- **Medido.** Com as aberturas de arquivo anotadas durante cada `parecer publicar` do módulo de teste, rodado sozinho: 31 leituras da lista e 22 do detector, todas na pasta temporária e nenhuma no repositório. 16 testes, sem falha, erro ou pulado.
- **A lista da develop segue provada.** T3 e T4 encurtam a lista da ferramenta e só recusam pela da develop do servidor; o caso inverso só recusa pela da ferramenta. Os termos são inventados, e a lista real do repositório, conferida, não acusa nenhum deles: lida por engano, o teste falharia.
- **A âncora do Forge não muda.** `origin_do_forge` lê o manifesto por `PLUGIN` (`bin/forge-check:1637`), ainda o temporário; T6 e T8 seguem valendo.
- **A falha fechada não muda.** Sem o `bin/forge-copia` ao lado, `conferir_historico` continua recusando (`bin/forge_pareceres.py:751`). A linha nova só evita que o teste guarde um módulo cuja pasta já foi apagada; na linha de comando, cada execução carrega o seu.

Afrouxamento real: não. Nenhuma asserção, caso, mutante ou regra saiu ou mudou.

## CI e limites
- CI do head verde na execução 53289197828, com as 10 partes da suíte; só `bateria (espera parecer)` fica pendente, à espera dos pareceres.
- O CI deste PR não executou mutantes: o registro diz "sem spec de mutação no diff". A prova acima vem da leitura e da medição, não de mutação neste head.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura e pelo módulo de teste alterado, sem varredura: o diff não traz segredo, dependência nem configuração.
