---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-papel
commit: cd829776e39f47be4c862a6e9cfdbbe69fd6e823
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049 (E1.4258, PR 1898)

Gatilhos: controles do Forge (hooks/conformidade.py, política `pr_criar`).

- ci: cd829776e39f47be4c862a6e9cfdbbe69fd6e823 verde

afrouxamento real: não. O diff só acrescenta: nenhuma linha saiu de `hooks/conformidade.py`, a política `hooks/conformidade.json` não mudou e as duas conferências novas só sabem recusar (`barrar`) ou voltar sem efeito. O rótulo `afrouxa-regra` já estava no PR, posto pela conta do dono em 28/12/2026; ele cobre a mudança em arquivo protegido, não uma regra mais fraca.

## O que foi conferido
- Quem não tem o papel é recusado por nome, caminho, interpretador, lançador modelado, shell com texto, substituição e programa opaco, no projeto e na sessão do Forge (`hooks/conformidade.py:4265` e `:4274`). O `tech-lead` segue abrindo.
- Ler, procurar e citar segue livre: 12 leituras comuns além das do teste passaram nos dois modos.
- `tests/test_conformidade_abrir_pr_papel.py` rodado no head: 6 testes, verdes. A suíte inteira e a mutação são as do CI.
- 51 sondas próprias, cada uma nos dois modos, só contra a decisão do hook; nenhum comando foi executado.

## Limites declarados
São reais e alcançáveis por agente sem o papel que queira desviar: o hook lê a grafia, e a linha que não mostra a ferramenta como o programa que roda passa. **Não bloqueiam**:
- Ganho pequeno: a ferramenta só abre rascunho, depois das conferências locais. O merge segue nos portões próprios (pareceres, CI e o papel que mescla), que este PR não toca.
- Sem regressão: na base, a chamada direta já passava para qualquer papel. O PR fecha o caminho comum, o do agente que erra de papel.
- Fechar cada forma indireta não muda o quadro: a garantia contra desvio deliberado é a permissão no servidor, como o corpo do PR já diz.

## Texto público
O corpo do PR, o fragmento e as mensagens de commit não ensinam o desvio: descrevem o limite por categoria, sem comando. O comentário do código é mais específico que o corpo (A2).

## Achados
- A1 (recomendado) hooks/conformidade.py:3180 · o filtro prévio (também em :4207) exige um trecho literal do nome antes de avaliar o curinga; se o curinga cobre esse trecho, a chamada passa nos dois modos, e o corpo do PR promete o caminho com curinga. Severidade baixa.
- A2 (recomendado) hooks/conformidade.py:4268 · não explorável: a docstring enumera as formas que a conferência não reconhece, e o corpo do PR já diz o mesmo em termos neutros. Alinhar ao texto do corpo; não há comando pronto nem segredo exposto.

## Sondas

## Detalhe dos achados
- **A1.** Caminho de ataque: agente sem o papel escreve o caminho da ferramenta com curinga na parte do nome que o filtro usa; o shell o resolve e o hook não chega ao `glob_casa`. Ganha um PR em rascunho. Baixa, e não bloqueia: os limites declarados já dão o mesmo efeito, e a base aceitava a chamada direta. Correção mínima: deixar o filtro prévio passar também a palavra com curinga e um caso por modo no teste; se o custo do corpus não permitir, restringir a promessa no corpo do PR e na docstring. Esforço P. Dono: autor do PR.
- **A2.** Informativa. Correção mínima: trocar a enumeração pela frase do corpo do PR. Esforço P. Dono: autor do PR.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, o teste do PR e as sondas locais. Não verificado: a comparação por sonda com a criação direta de PR, porque o hook da sessão recusou o comando que a continha; não foi refeita por outro caminho. Varredura de segredos e de dependências não rodou aqui (ferramentas ausentes na estação); o diff não toca credencial nem dependência.
