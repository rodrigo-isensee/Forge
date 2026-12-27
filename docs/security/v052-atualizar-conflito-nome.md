---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-atualizar-conflito-nome
commit: 4e1a5d12a803651bf780a135d9cf052211841dfb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v052, conflito com nome fora do comum no `forge atualizar` (E900.499, PR 1818)

Aprovado. O nome do arquivo em conflito sai escapado e a mesclagem é desfeita quando a lista falha. O A1 é da mesma função, já existia antes do PR e não bloqueia.

afrouxamento real: não.

- ci: 4e1a5d12a803651bf780a135d9cf052211841dfb verde

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; parecer pedido pelo brief, porque nome vindo da develop vai à tela.

## Achados
- A1 (recomendado) bin/forge-atualizar:361 · o conteúdo de `.forge/versao` vindo da develop sai cru na tela, logo antes da pergunta de manter a versão: reproduzido com sequência de escape e marca de direção. Passar `da_develop` e `nossa` por `mostrar`.

## Sondas

## Detalhe dos achados
**A1, severidade baixa, esforço P, dono: o autor do PR.** Quem consegue enviar à develop do projeto grava em `.forge/versao` um valor com sequência de escape do terminal. Se ela avançar durante a atualização e o conflito for só nesse arquivo, o valor chega cru ao terminal do dono e pode disfarçar o aviso e a pergunta que vêm em seguida. O ganho é pequeno: Enter responde não, e responder sim mantém a versão nova do próprio upgrade. A comparação de versões deve continuar com o valor original; só a impressão muda. Vale um teste com esse conteúdo.

## Respostas ao brief
Sondas em repositório descartável, chamando `integrar_develop`; as dos nomes rodaram com `core.quotePath` ligado e desligado.

| Ponto | Resultado |
|---|---|
| Caractere de controle no nome (sequências de escape, tabulação, faixa C1) | Escapado; nada cru na saída |
| Marca de direção e separadores de linha do Unicode | Escapados |
| Quebra de linha e retorno no nome | Escapados; a mensagem continua numa linha só |
| Byte inválido no nome | Escapado; não estoura |
| Lista com `-z` (`:353`, `:356`) | Nome chega inteiro; `.forge/versao` seguido de quebra de linha não se passa pelo arquivo de versão e não abre a pergunta |
| `.forge/versao` junto de outro arquivo | Não pergunta; desfaz e mostra os dois |
| Conflito só na versão, com arquivo novo de nome inválido | Resolvido; nome escapado nos trazidos |
| Leitura da lista falha (`:354`) | O erro sobe, `desfazer_mesclagem` desfaz e confere o HEAD; provado pelo teste do PR |
| Conteúdo de `.forge/versao` com byte inválido | Desfeita pelo tratamento de erro inesperado |

## O que foi conferido
- `git_em_bytes` (`:42`) mantém as proteções de `git`: monitor de arquivos desligado e sem descer a submódulo. Os argumentos são fixos e vão em lista, sem interpretador de comandos; nenhum nome lido volta a um comando.
- Módulos `test_atualizar_conflito_nome` e `test_atualizar_nome_na_recusa`: 9 testes verdes aqui.
- CI do head revisado (run 51956692141): as 10 partes da suíte, a instalação e a mutação das duas specs do diff verdes; faltava só a etapa que espera o parecer.

## Limites
- O comando `forge atualizar` inteiro não foi rodado, só a função que traz a develop.
- O efeito do A1 na tela não foi observado num terminal; a prova é a saída com os caracteres crus.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, sondas locais e o CI; nenhuma varredura adicional foi rodada.
