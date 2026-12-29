---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-abrir-pr-rotulo
commit: ce2769fbb8da64fec126579dff462ebbc2337857
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, linha do rótulo escrita na abertura do PR (E900.788, PR 1956)

**Veredito:** aprovado, sem achado.

afrouxamento real: não. A abertura recusa os mesmos casos de antes, a catraca não mudou e o CI segue exigindo o rótulo do dono antes do merge. O diff só troca o marcador do modelo por um relato.

Gatilhos: nenhum da lista da R-SEGURANCA (o diff toca `bin/forge-abrir-pr`, um teste, uma spec de mutação e o fragmento de changelog).

- ci: ce2769fbb8da64fec126579dff462ebbc2337857 verde

## Achados

## Sondas

## O que foi conferido
- **Nomes de arquivo e de teste:** entram na linha só por `em_codigo` (`bin/forge-abrir-pr:148-150`), que deixa passar letras sem acento, dígitos e poucos sinais; o resto vira escape. Sondei crase, arroba, abertura de comentário, controle de direção do texto, emoji e letra acentuada: nenhum chegou ao corpo sem escape.
- **Quedas de contagem:** entram sem escape, mas não carregam nome. `quedas_aceitas` (`bin/forge-abrir-pr:111-114`) remonta a frase com um rótulo de lista fechada e dois números; o texto livre que vem depois na linha da catraca é descartado. Um nome com quebra de linha feito para imitar uma queda consegue, no máximo, mudar números, e o arquivo dele continua listado como acusado.
- **`sem afrouxamento real` com algo acusado:** não encontrei entrada que o produza. A frase só sai com a lista vazia (`bin/forge-abrir-pr:131-132`), e a lista só fica vazia, sem falta, quando a catraca sai com 0. Saída diferente de 0 sem motivo reconhecido, ou misturada com outra violação, vira falta: o marcador fica e o PR não nasce (`bin/forge-abrir-pr:363-365`).
- **Aparência de decisão do dono:** a linha com acusação começa sempre por `espera o rótulo`. O leitor da catraca só reconhece decisão no início da linha (`tests/catraca.py:2004-2007`), e o relato ocupa uma linha só.
- **Linha do autor:** a já preenchida, o marcador alterado e o corpo com mais de uma linha de rótulo ficam como vieram (`bin/forge-abrir-pr:136-145`).

## Limite conhecido, fora do diff
A linha relata a catraca que acompanha a ferramenta, e não a da base que o CI roda. Se as duas diferirem, o texto do corpo pode ficar atrás do CI. Isso não libera merge: quem decide é a catraca do CI, com o rótulo do dono. O carregamento já era assim antes deste PR, e o critério de reversão do PR cobre o caso.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação, a catraca e a spec de mutação do diff terminaram verdes; só `bateria (espera parecer)` estava pendente, à espera dos pareceres. Aqui rodaram `tests/test_abrir_pr_rotulo_do_modelo.py` (10 testes) e `tests/test_forge_abrir_pr.py` (77 testes), verdes, e 13 sondas locais das funções, com a saída da catraca simulada.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e sondas locais; não rodei aqui varredura de segredo nem análise estática.
