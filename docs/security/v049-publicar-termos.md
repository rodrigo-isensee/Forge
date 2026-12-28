---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-termos
commit: 813ffa6c9cbae5026880632aa04e7c5308a48070
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, PR 1901 (E1.4243), etapa E1.4267

- ci: 813ffa6c9cbae5026880632aa04e7c5308a48070 verde

afrouxamento real: não. O diff só acrescenta uma recusa ao `parecer publicar`; nenhuma conferência que existia deixou de recusar, e a lista, o detector, a catraca, os hooks e o CI não mudaram.

## Gatilhos
Gatilhos: controles do Forge (`bin/forge-check`, protegido pela catraca)

## Parecer
Aprovado, sem achados.

**A recusa ou os logs repetem o termo?** Não. A violação traz só o número da linha (`bin/forge-check:5205`), e a falha de leitura traz só o nome da classe do erro (`bin/forge-check:5208`). A recusa por termo sai sozinha (`bin/forge-check:5225`), antes das conferências que poderiam citar um trecho do texto. A única mensagem anterior a ela mostra o caminho que o próprio chamador digitou, e só no terminal dele.

**A recusa vem antes de qualquer envio?** Sim. `cmd_parecer_publicar` retorna 1 logo depois de `recusa_do_publicar` (`bin/forge-check:5247`); a primeira chamada ao `gh` fica depois, em `publicar` (`bin/forge_pareceres.py:520`). Até ali só há leitura local. O texto é lido uma vez, e o que foi conferido é o mesmo que seria enviado: trocar o arquivo no meio não adianta. Os testes novos conferem que o `gh` não é chamado.

**A branch revisada consegue desligar a conferência?** Não, com a ferramenta instalada. A lista e o detector vêm da pasta da ferramenta, o repositório é reconhecido pelo `origin`, e a lista da `develop` do servidor só soma. Lista ou detector ilegível recusa; `origin` ilegível conta como Forge.

**Os projetos seguem como hoje?** Sim. Com outro `origin` legível, a função volta vazia antes de ler a lista (`bin/forge-check:5191`), o que o teste de projeto prova também com a lista ilegível.

## Limites declarados
Nenhum é explorável: quem escreve o parecer é um papel do próprio time, com autoria conferida, e não ganha nada ao contornar a conferência. O risco é de engano, não de ataque.

- **Termo de stack não conferido:** fora do objetivo do PR; segue com o CI, como antes.
- **Termo partido por caractere invisível ou por marcação:** confirmado na sonda. O detector é o mesmo do CI, então a conferência nova não fica atrás dele. Um engano comum não produz essa forma.
- **Ferramenta rodada da cópia revisada:** o código seria o da cópia, e nenhuma conferência feita por ele se sustentaria. Já era assim para todo o `publicar`; o rito manda usar a ferramenta instalada.
- **Não declarado, sem efeito prático:** se a cópia não tem a referência da `develop` do servidor, vale só a lista da ferramenta, sem aviso. Com a ferramenta instalada, essa lista já basta.

## Achados

## Sondas

## Detalhe dos achados
Sem achados. Sonda própria, fora do repositório e com termos inventados: a conferência linha a linha, como no diff, contra o detector no texto inteiro, em 186.624 combinações de palavras e separadores. Nenhuma diferença: dividir em linhas não deixa passar termo que o detector acharia. Caixa, acento e letra de largura cheia são achados.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Executei só `tests/test_publicar_termos.py` (16 testes, OK). A suíte e a mutação são as do CI do head: o job de mutação da spec deste PR passou; não li o registro dele. Não rodei varredura de segredos: as ferramentas não estão no ambiente; li o diff à mão e não há segredo.
