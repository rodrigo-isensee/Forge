---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-modelo-seguranca-volta
commit: 821ed1e337705e75819a7ec4de850cfc7329450a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, modelos do parecer de segurança na volta (E900.653, PR 1937)

**Veredito:** aprovado, sem achado. Revisão feita por outra instância que não a autora.

afrouxamento real: não. O diff só acrescenta texto aos dois modelos e um fragmento de changelog; nenhuma linha saiu, e nenhum código, hook, teste ou regra mudou. O texto novo mantém no bloco o que segue aberto e pede prova do que fechou.

- ci: 821ed1e337705e75819a7ec4de850cfc7329450a verde

## Achados

## Sondas

## Gatilhos
Gatilhos: nenhum

## Detalhe dos achados
Sem achado. O que foi conferido no diff de a6db72eb6a688879da36fc1e0bd6d184b0ddb02e a 821ed1e337705e75819a7ec4de850cfc7329450a:

- **As duas linhas dizem a verdade** (`docs/security/_modelo.md:25-26`). Pareceres de volta montados de cada um dos dois modelos passaram pelo validador do `forge-check`, no modo estrito, com o mesmo resultado nos dois:
  - aprovado, com o fechado em prosa e o bloco vazio: aceito;
  - reprovado ou `riscos-aceitos`, com o fechado em prosa e o aberto no bloco: aceito, e o leitor do bloco devolve só o aberto;
  - reprovado, com tudo só em prosa: recusado;
  - prosa do fechado dentro do bloco: recusada.
- **O bloqueante aberto não some:** a linha 26 o mantém no bloco, com o mesmo id, e prende o veredito a `reprovado` ou ao aceite do usuário. O mesmo id, no mesmo arquivo, é o que a conferência da revalidação reconhece como achado repetido (`bin/forge-check:5810`).
- **Nada saiu dos modelos:** são três linhas acrescentadas em cada um (duas de texto e uma em branco), e os dois arquivos seguem iguais byte a byte.
- **Texto público:** as linhas novas, o fragmento e a descrição do PR têm termos neutros, sem segredo nem dado de projeto.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do diff, sondas locais no validador e os três arquivos de teste que citam os modelos (`tests/test_achado_teto_doc.py`, `tests/test_modelos_citados.py` e `tests/test_modelos_parecer_avisos_2.py`), verdes. A suíte e a mutação são as do CI do head. Varreduras de segredo e de análise estática não foram rodadas aqui: o diff é só texto.
