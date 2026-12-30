---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-promover-nome-com-acento
commit: 3b0f5b485108a91ce94ef31fc07adb370af1596a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, etapa E900.1027 (PR 1995, revalidação)

Gatilhos: controle do Forge (script da promoção)

- ci: 3b0f5b485108a91ce94ef31fc07adb370af1596a verde

Resumo: o A1 está fechado nas quatro pastas de parecer: o arquivo que muda de tipo e vira parecer reprovado para a promoção em todas elas. Fica uma recomendação nova, sem ganho para quem ataca, que não segura o PR.

afrouxamento real: não. Nas sondas, nenhum caso que parava na versão anterior passou a seguir. O delta acrescenta uma forma de mudança à lista e uma recusa; no fragmento pendente, só muda o texto da recusa.

## Achados
- A2 (recomendado) scripts/promover-homolog.py:238 · não explorável: a leitura da lista ainda segue uma preferência da cópia ou do repositório sobre item sem texto próprio. Nenhum veredito se perde. Correção: fixar a preferência na própria chamada, com um teste; conferida numa cópia.

## Sondas

## Detalhe dos achados
Lido: o delta desde 113d408da4bf213ba2c74af4ee2f36a49eda1bf0 e, no script da promoção, o que ele toca.

**A1 fechado.** A lista passou a incluir a mudança de tipo, e o arquivo que não é comum é recusado antes da regra do documento livre (`scripts/promover-homolog.py:238` e `:246`). Provas: as sondas da rodada anterior, estendidas às quatro pastas, e os testes novos de `tests/test_promover_nome_com_acento.py`.

| Família | Resultado na versão nova |
|---|---|
| Arquivo de outro tipo que vira parecer reprovado | para e diz o arquivo |
| Arquivo de outro tipo que vira parecer aprovado | passa e entra na conta |
| Parecer aprovado que vira arquivo de outro tipo | para e diz o arquivo |
| Arquivo de outro tipo, novo, inclusive na pasta de documento livre | para e diz o arquivo, salvo o A2 |
| Documento livre, arquivo executável e nome com sinais especiais, legítimos | passam, como antes |

**Formas de mudança fora da lista.** Fica fora só o arquivo apagado, como antes: ele não traz veredito.

**A2.** Severidade informativa, esforço P, dono: o autor do PR. Já era assim antes do PR. O item que pode sumir da lista não guarda texto de parecer, e o efeito é o mesmo de não haver o arquivo; por isso não há ganho. O detalhe foi entregue ao dono fora deste arquivo.

**Mensagem do fragmento.** O nome segue com escape, numa linha só. O comando indicado leva a versão já conferida como número, e o teste novo o executa com sucesso.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado: os dois módulos de teste da promoção (104 testes, verde) e sondas locais em repositório, casa e remoto descartáveis, só no modo de ensaio; suíte e mutação são as do CI.
