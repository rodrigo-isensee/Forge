---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-confere-contrato
commit: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, o publicar confere o contrato do parecer (E900.1071, PR 1999)

**Veredito:** aprovado, sem achado.

- afrouxamento real: não. O diff só acrescenta uma recusa, nos dois lugares que leem o texto publicado; nenhuma conferência, regra ou asserção de teste saiu. Na spec `tests/mutantes/v049-g2-c4-corpo-conferido.json` mudou só o trecho citado: a guarda e o teste são os mesmos.
- ci: 7ebc2996e4a02f63a9feb80c52186a17fd1ca421 verde

Gatilhos: controles do Forge (`bin/forge-check`, conferência do parecer).

## Achados

## Sondas

## Respostas do brief
- **Resta forma de o parecer passar sem o contrato certo?** Não, nos 74 cabeçalhos exercitados contra o leitor de referência (`bin/forge-check:267`): em nenhum a função nova (`bin/forge-check:2561`) aceitou texto em que o leitor lê valor diferente de `1`. Caixa trocada, chave repetida, chave entre aspas, caractere de largura zero no valor, campo só no corpo e cabeçalho fechado antes do campo são recusados. O espaço em volta do valor, inclusive o de outros códigos (como U+00A0 e U+2028), segue aceito: o leitor também o descarta e lê `1`.
- **Chave com caractere estranho no meio da palavra, ao lado da linha certa:** a função nova não a conta, e o leitor também não a lê como o campo; o valor lido segue `1`. No publicar, a conferência estrita do cabeçalho acusa a linha.
- **Outro leitor na `develop` aceita o que o publicar agora recusa?** Só na grafia: o leitor do parecer em arquivo (`bin/forge-check:309`) aceita o campo sem o espaço depois dos dois-pontos, com o mesmo valor `1`. Dos outros 10 cabeçalhos recusados que comparei, nenhum vale como parecer em arquivo: ou sai como violação, ou não conta. Isso já era assim antes deste PR e não muda o veredito de ninguém.
- **Quem lê o status sem passar pela função nova** (`bin/forge-enviar-pareceres:115`, `bin/forge-vigia:79`) não decide aprovação: o primeiro só junta o texto já publicado, que o `forge-check pr` confere depois; o segundo só procura reprovado.
- **Custo da entrada:** cabeçalhos de 200 mil caracteres foram conferidos em até 0,04 s.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e as duas specs de mutação do diff terminaram verdes; os checks que faltam esperam o parecer ou o rótulo. Aqui rodou só `tests/test_publicar_contrato.py`: 6 testes, verdes. As sondas chamaram as funções direto, sem publicar nada.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais. Os logs do CI não foram lidos: vale o resultado dos checks.
