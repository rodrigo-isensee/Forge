---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-pasta-da-maquina
commit: 973cb34c258e230724871ec56d8fc3730c76a55f
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, pasta de estado da máquina no hook `conformidade` (E900.621, PR 1931)

**Veredito:** aprovado, sem achado. A pasta de estado da máquina passa a ter a mesma proteção do estado dos hooks, e o uso legítimo segue livre.

afrouxamento real: não. O diff só acrescenta uma entrada a cada uma das duas listas de `hooks/conformidade.py`; nenhuma entrada, recusa ou asserção de teste sai. O rótulo é pedido só por o arquivo ser protegido.

Gatilhos: hook `conformidade`.

## Achados

## Sondas

## O que foi conferido
- **Entrada da política:** `hooks/conformidade.py:5087` usa a mesma grafia de `hooks/conformidade.json:60`, com a barra final. A comparação é pelo texto exato, então a proteção vale; a pasta vizinha de nome parecido não entra.
- **Erro interno do hook:** `hooks/conformidade.py:5102` inclui a pasta no padrão que recusa na dúvida. Os documentos da área de trabalho e os arquivos do repositório seguem livres nesse caminho.
- **Requisitos deste corte:** os três foram cumpridos em `tests/test_autoria_pasta_da_maquina.py`: a recusa nas quatro ferramentas de escrita e por link, para três papéis; a recusa no erro interno; a leitura e os documentos livres. Cada um tem mutante em `tests/mutantes/v052-autoria-pasta-da-maquina.json`.
- **Spec alterada:** em `tests/mutantes/v0478-guardas-conformidade-2.json` muda só o texto procurado, que acompanha a linha nova; a guarda e o teste são os mesmos.
- **Isolamento dos testes:** casa, pasta e repositório são fictícios; a pasta real da máquina não é lida nem gravada.

## CI e testes
- ci: 973cb34c258e230724871ec56d8fc3730c76a55f verde
- Aqui rodou só `tests/test_autoria_pasta_da_maquina.py`: 3 testes, verdes.
- Sonda própria no hook, com casa fictícia, 22 casos: as 10 escritas na pasta (pelo Bash e pelo Write, com remoção e troca da pasta acima) foram recusadas; os 12 usos legítimos passaram, entre eles listar, copiar para fora, citar a pasta numa mensagem de commit e gravar em pasta vizinha.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sonda local. A suíte e a mutação são as do CI; não foram repetidas aqui.
