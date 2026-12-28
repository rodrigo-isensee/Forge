---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: 3c5bf66d7781ee1125b06f735c572b87361cc881
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: PR 1890, revalidação depois da volta (E1.4228)

**Veredito:** aprovado. O A1 está resolvido: em 78 grafias do cabeçalho, nenhuma deixou o reprovado publicado virar aprovado no mesmo commit.

afrouxamento real: não. A leitura passa a aceitar o parecer com branco sobrando, mas pelo veredito que o revisor escreveu e que o `forge-check` já lia assim ao publicar. Nenhum controle sai nem fica mais fraco. O rótulo é pedido porque o arquivo é de controle.

- ci: 3c5bf66d7781ee1125b06f735c572b87361cc881 verde

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, leitura do cabeçalho do parecer publicado).

## Achados
- A2 (recomendado) bin/forge_pareceres.py:552 · não explorável: sem trava entre a leitura e o status (linha 564), duas publicações opostas do mesmo papel ao mesmo tempo ainda se cruzam. Já era assim na `develop` e pede a conta dona, que grava status sem o comando. Fora do delta; vira cartão.

## Delta lido
De e00b2d345c6189eddb9ff766ef2984101b9d64fe a 3c5bf66d7781ee1125b06f735c572b87361cc881, pelo `forge-check parecer delta`. No domínio, só a função `frontmatter` de `bin/forge_pareceres.py:220`. Li também os testes, as specs de mutação e o fragmento.

## Achados anteriores
- **A1 (bloqueante): resolvido.** O valor perde o branco das pontas (`bin/forge_pareceres.py:226`) e a linha `---` com branco abre e fecha o cabeçalho (`bin/forge_pareceres.py:223`), como no `ler_frontmatter` (`bin/forge-check:267`). As quatro grafias das sondas anteriores agora recusam o aprovado com rc 1. Teste: `test_branco_no_cabecalho_do_reprovado_nao_deixa_aprovar`.
- **A2 (recomendado): aberto**, declarado no PR em "Fora deste PR". Revi a gravidade: não há fronteira de confiança cruzada, por isso a marca.

## Grafias sondadas
Cada uma pelo `parecer publicar`, com o `gh` falso dos testes: o reprovado na grafia e, depois, o aprovado normal no mesmo commit.

| Grupo | O reprovado | O aprovado depois |
|---|---|---|
| espaço e tab (as quatro de antes e mais três) | publica | recusado |
| outros brancos (não separável, largo, ideográfico, tab vertical, quebra de página, separadores de linha), no valor e nas linhas `---` | publica | recusado |
| fim de linha do Windows, CR sozinho, CR dobrado | publica | recusado |
| `branch:` sem espaço ou com tab no lugar dele | publica | recusado |
| fecho `---` recuado, linha em branco no cabeçalho | publica | recusado |
| campo repetido, igual ou diferente | recusado, sem status | aceito: não há reprovado publicado |
| maiúscula no campo ou no valor, aspas, campo recuado | recusado, sem status | aceito, idem |
| caractere invisível que não é branco (largura zero, marca de ordem de bytes, nulo) | recusado, sem status | aceito, idem |

Total: 48 publicaram o reprovado e recusaram o aprovado; 30 nem publicaram o reprovado, e o comando avisou com rc 1.

Comparei ainda os dois leitores em 86.309 cabeçalhos gerados que o `forge-check` aceita: `branch` e `afrouxa` nunca saíram com valor diferente. A única diferença é o campo ausente quando falta o espaço depois dos dois pontos, e aí a guarda conta como a mesma branch e recusa.

## É afrouxamento?
- **O que passa a valer:** o status de um parecer com branco sobrando, antes descartado por M8.1. Conta, registro, sha256 do comentário, commit, branch, pedido, tipo e veredito seguem conferidos (`bin/forge_pareceres.py:251`). Campo de fato diferente segue recusado, com ou sem branco. Teste: `test_branco_sobrando_nao_esconde_campo_diferente`.
- **`afrouxa: não` na catraca (`tests/catraca.py:1503`):** comparei o leitor antigo e o novo em 18 casos. Mudaram quatro. Três passam a dispensar o rótulo: espaço no fim, dois espaços e tab no fim, todos com `não` escrito pelo revisor. Um deixa de dispensar: a linha no corpo, depois de um fecho `---` com espaço.
- **Seguem pedindo o rótulo:** `sim`, com ou sem espaço; campo ausente, repetido ou recuado; sem acento; com maiúscula; com ressalva; parecer reprovado; outra conta; outro commit.
- **Sem ganho para quem ataca:** quem consegue publicar o texto com espaço já consegue publicá-lo sem o espaço.

## Provas e ferramentas
- CI do head 3c5bf66d7781ee1125b06f735c572b87361cc881: suíte, mutação, bateria e instalação concluídas e verdes; esperam só o parecer e o rótulo.
- Rodados aqui: os 5 testes novos da volta e outros 2 da mesma classe, verdes. A suíte inteira e a mutação são as do CI.
- Nada foi testado no GitHub real; as sondas usam o `gh` falso.
- Faltam no PATH a ferramenta de segredos, o SAST e o linter de segurança de workflows; a lacuna fica com os passos do CI.
- Riscos aceitos: nenhum.
