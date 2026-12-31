---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-forge-check-folga
commit: af2fdefccee0c78d0799bc72f10f8502a65a94f8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, leitura de custo da transcrição em módulo próprio (E900.1281, PR 2029)

**Veredito:** aprovado para a `develop`. Nenhum achado.

- afrouxamento real: não. O código foi movido sem mudar nenhuma condição, e o módulo novo já nasce protegido pela catraca, como o `bin/forge-check`.

Gatilhos: controles do Forge (`bin/forge-check` e o módulo novo dele, caminhos protegidos pela catraca).

- ci: af2fdefccee0c78d0799bc72f10f8502a65a94f8 verde

## Achados

## Sondas

## O que foi conferido
- **Movimento de código:** as duas funções que saíram do `bin/forge-check` têm o mesmo corpo em `bin/forge_check_transcript.py:9-44`; a forma da data e o marcador de agente chegam por parâmetro, do próprio `bin/forge-check:9013-9014`. Nenhum outro uso das funções antigas ficou em `bin/`, `hooks/` ou `scripts/`.
- **Carregamento:** `bin/forge-check:8990` usa o `modulo_do_bin` (`bin/forge-check:14198`), o mesmo dos outros módulos, que põe a pasta da ferramenta na frente da busca. Um arquivo de mesmo nome na pasta atual ou no caminho de módulos do ambiente não foi carregado, e a saída foi a mesma.
- **Arquivos protegidos:** o prefixo `bin/forge_check_` já está na lista da catraca (`tests/catraca.py:51`) e cobre o módulo novo; não é preciso acrescentar nada. O que ele lê só vira número e marcador de custo; nenhum veredito encontrado depende dele.
- **Transcrição fora da forma:** em 21 entradas sintéticas (malformada, vazia, muito grande, muito aninhada, campos de tipo errado, link para fora da pasta, link quebrado, em laço e arquivo ausente), a `develop` e o head deram o mesmo código de saída e a mesma saída padrão. A mensagem de erro também é a mesma, salvo a posição no rastro e, na muito aninhada, o número de memória que o interpretador imprime. O texto marcado das entradas não apareceu em nenhuma saída.
- **Escrita e rede:** o módulo não abre arquivo, não roda programa e não usa rede.

## CI e testes
No head revisado, a suíte, a instalação, a conferência da catraca e as duas specs de mutação do diff terminaram verdes; pendentes só `bateria`, que espera o parecer, e `catraca`, que espera o rótulo. Aqui rodaram `tests/test_forge_check_transcript.py` (11 testes, verdes) e as sondas próprias, em pasta descartável, comparando a `develop` e o head.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei varredura de segredo nem de análise estática nesta revisão.
