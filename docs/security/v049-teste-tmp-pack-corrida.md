---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-teste-tmp-pack-corrida
commit: a138460e8a0f3837fcf6e47f66bd45babe42987a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-27
---
# Review de segurança: v049-teste-tmp-pack-corrida (E1.4131, PR 1837)

Pode entrar. O teste deixa de depender da ordem entre a gravação do git e o envelhecimento do arquivo, e continua provando que a limpeza não apaga o arquivo de um git vivo. O diff só toca o auxiliar `index_pack` do teste e o fragmento do changelog; `bin/forge-copia` não muda.

## Gatilhos
Gatilhos: nenhum item da lista da `R-SEGURANCA`; o parecer vem da exigência dos três pareceres por PR (`forge-check classe`: classe T).

## Detalhe
- **Ainda prova que o git vivo segura o arquivo.** O arquivo sai do auxiliar com 3 dias (`tests/test_forge_copia_tmp_pack.py:115`), passa pelo filtro de idade (`bin/forge-copia:2082`) e só a conferência de quem o tem aberto o segura. Os testes A2.7 e A2.10 seguem exigindo que ele fique e a frase com o pid do git (`:204-205`, `:401-402`). Se a conferência deixasse de ver o processo, o arquivo seria apagado e os dois ficariam vermelhos.
- **Ainda prova o outro lado.** Com o git morto, o mesmo arquivo tem de sair (`:206-209`). Uma limpeza que nunca apagasse também ficaria vermelha.
- **O conserto não esconde falha.** Não há `skip`, nova tentativa da limpeza nem asserção afrouxada. A espera acontece antes de a limpeza rodar e tem o mesmo limite de antes (`:107-112`). Se o cabeçalho não chegar, `:113` falha; ela é mais estrita que a anterior, porque exige um arquivo só e com o tamanho exato.
- **O A2.2 fica mais forte.** Antes, o arquivo do git podia ficar só por ser novo, sem ninguém notar, porque esse teste não confere a frase para ele (`:197-198`).

## Riscos aceitos e ferramentas
Nenhum risco aceito.

- ci: a138460e8a0f3837fcf6e47f66bd45babe42987a verde

No CI do head, só `bateria (espera parecer)` estava pendente. Rodei localmente só o arquivo do teste: 30 testes verdes, com a máquina carregada (carga de 15 a 20).

Limites do que conferi:
- **Mutação:** o CI não rodou mutante neste PR ("sem spec de mutação no diff"). Os 34 mutantes mortos são relato do autor, que não repeti; a conclusão acima vem da leitura do código e do teste.
- **Medição do autor:** as 30 rodadas com atraso forçado também são relato dele, que não repeti.
- **Varreduras:** sem varredura de segredo nem de dependência; o diff, lido inteiro, não traz nenhum dos dois.
