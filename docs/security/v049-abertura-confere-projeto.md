---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: fb85981ea1edade8bdbd643c170d057eeb04329c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-abertura-confere-projeto (E1.4037, PR 1825, volta E1.4031)

Aprovado: a pasta conferida é a mesma em que o git do projeto roda dali em diante, também na abertura por subpasta e por link.

## Gatilhos
Gatilhos: controle do Forge (conferência do repositório na abertura de sessão).

## Delta lido
De `bf6fa8b25d67f3da6ed82cb58fe9fd503135f795` a `fb85981ea1edade8bdbd643c170d057eeb04329c`; no domínio, `bin/forge_sempre_atual.py` e `hooks/doutor.py`.

- **Mesma pasta:** a raiz é achada uma vez pelo disco (`bin/forge_sempre_atual.py:902`), conferida (`:870`) e usada no `-C` de todo git do projeto (`:864`). A pasta aberta já chega com os links resolvidos (`:213`).
- **Ordem:** recusado pelo disco, nenhum git roda. A leitura do `origin` passou para antes da leitura da config; é local, e a busca e a cópia temporária seguem depois das duas conferências.
- **Saída de erro fora da resposta:** só nas leituras locais. O código de saída continua decidindo, e a falha segue virando recusa.
- **Recusa sem registro:** o projeto sem `.forge/versao` na raiz não ganha linha, mas continua recusado. Muda o registro, não a decisão.
- **`hooks/doutor.py:234`:** só escolhe a causa mostrada no aviso de versão parada; não decide nada de segurança.

## Casos exercitados no head
Sondas locais em repositórios de brinquedo, anotando a pasta de cada git do projeto:

| Caso | Resultado |
|---|---|
| Link para a raiz, link para a subpasta, subpasta de worktree | branch preparada, todo git na raiz conferida |
| Subpasta que é repositório sem cópia de trabalho, ou com `.git` pendente | branch preparada, todo git na raiz conferida |
| Link de dentro do projeto para pasta fora dele, sem repositório | sai sem nenhum git |
| Subpasta com `.git` que aponta para outro repositório | recusada, sem nenhum git |
| Pela subpasta: `.git` desviado ou por ligação simbólica | recusada, sem nenhum git |
| Pela subpasta: `.git` incompleto com outro repositório acima | recusada na primeira leitura |
| Pela subpasta: filtro na config do repositório, na da cópia de trabalho, em arquivo incluído ou com a seção em maiúsculas | recusada antes da busca |

Afrouxamento: não. A subpasta, que a rodada anterior deixava de fora, volta a ser atendida com a conferência completa da raiz.

## Achados anteriores
A rodada anterior não teve achado.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. A avaliação além do que este PR se propõe a fechar vai ao Jarvis à parte.

Suíte: CI do head (run 52011201803, `headSha` igual, `success`): suíte 1 a 10, instalação, mutação das duas specs do diff e teto de pulados.
- ci: fb85981ea1edade8bdbd643c170d057eeb04329c verde

Ferramentas: leitura estática do delta, sondas locais e os 39 testes das classes `ConfereOProjeto`, `VersaoParada` e `Buscar` no head (OK). Sem varredura de segredo nem de dependência: o delta não traz nenhum dos dois.
