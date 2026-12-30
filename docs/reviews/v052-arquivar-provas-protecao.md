---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-arquivar-provas-protecao
commit: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a guarda da parte arquivada do registro (E900.1275, PR 2025)

## Achados
- A1 (recomendado) hooks/conformidade.py:1848 · reproduzido: selo novo depois de VT, FF, FS, NEL, U+2028 ou U+2029 passa no Edit e no Write, e o `forge-check` o conta (lê por `splitlines`). A `develop` já deixa passar. Correção: trocar o `replace` do CR por juntar o `splitlines()` com LF.
- A2 (recomendado) hooks/conformidade.py:65 · reproduzido: em pedido CRLF com a referência, o Write que só acrescenta nota é recusado como referência escrita à mão, porque o `.*$` leva o CR do fim. Correção: no lugar do `.*$`, ir até o CR ou o LF. Nenhum dos 686 registros de hoje tem CR.

## Sondas

## Parecer
**Aprovado.** A parte arquivada e a linha de referência recebem as mesmas recusas do pedido, e a guarda vê a linha escondida por CR solto, que é o que a etapa pedia.

afrouxamento real: não. Contra a `develop`, nenhuma recusa some: o caminho aceito só cresce, as formas protegidas só ganham a da referência, e a conta antiga das linhas continua inteira, com a leitura do CR somada a ela.

O rótulo é pedido porque o PR muda um arquivo de controle, não porque afrouxe. Risco: o hook recusar uma edição legítima do registro, como no A2.

- ci: ed7a5c10146b5ee7b5d2daa72f5aefa6b4ab5f9b verde

### As mesmas recusas, sem copiar a regra
- As três guardas da edição (tirar, escrever prova, escrever decisão) usam um só reconhecedor de caminho, que serve o pedido e a parte. A forma da referência também é uma só, usada nas duas listas de linhas.
- No Bash, a pasta `arquivo` entra na função que já listava os pedidos. Sondas além do teste, todas recusadas na parte: `cd` seguido de `rm`, `git rm`, `git checkout` da pasta, `tee`, `truncate`, NotebookEdit e caminho com `..`.
- `rm` e `mv` com curinga passam, no pedido e na parte: a paridade se mantém, e o limite não é deste PR.

### As duas leituras de `linhas_de_portao`
Cada leitura tem a sua chave, então uma linha que some numa não compensa a que nasce na outra. A primeira é a da `develop`, sem mudança: a segunda só pode acrescentar recusa.

### Outros separadores de linha (A1)
| Separador antes do selo | `develop` | Este head | Com a correção |
|---|---|---|---|
| LF, no pedido | recusa | recusa | recusa |
| CR | passa | recusa | recusa |
| VT, FF, FS, NEL, U+2028, U+2029 | passa | passa | recusa |
| espaço (não é quebra) | passa | passa | passa |

Não bloqueia no review: a etapa pedia o CR, o buraco é anterior e este PR não o aumenta. O registro do pedido já deixou o peso dele para a segurança, na E900.1277. O texto do PR diz que a conta usa a mesma quebra de quem lê; hoje isso vale para LF e CR.

### `acrescenta_linha_de_portao` fora da `SEM_PROVA`
Correto e necessário: o caminho saiu da função, a varredura não a acha mais, e a lista não aceita nome que sobra. A função compara o arquivo com a edição e não procura prova, então não precisa do leitor das partes. A varredura passou aqui (3 testes).

### Os 13 mutantes com teste curto
Continuam morrendo, cada um pelo teste que a spec declara.
- **Prova:** o job dessa spec está verde em 1m06s. A ferramenta roda só os testes declarados e dá verde apenas se todos os mutantes morrem; teste pulado ou sobrevivente reprova.
- **Leitura:** conferi cada troca contra o teste dela. Todas invertem uma condição que o teste curto exercita, e os dois da guarda do pedido exigem a mensagem dessa guarda, não a de outra.
- Nenhum saiu da spec nem virou equivalente. O tempo caiu porque módulos inteiros deixaram de rodar.

Não rodei a mutação: vale a do CI.

### Testes
- `tests/test_partes_protegidas.py` e `tests/test_portao_pelo_resultado.py`: 14 testes verdes aqui.
- Tamanho: 63 linhas de código num arquivo, dentro do teto.
- A suíte e a mutação são as do CI. No PR, só está pendente o check que espera o parecer.
