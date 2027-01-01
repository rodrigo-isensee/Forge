---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-conteudo-no-servidor
commit: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, cópia cujo conteúdo já está no servidor (PR 2049, E900.1465)

Aprovado, sem mudança a pedir. O A4 e o A5 estão fechados, e o conserto não trouxe defeito novo: ele só acrescenta um caso em que a cópia fica. Nas sondas desta rodada, nenhuma cópia saiu com algo só dela.

- ci: 965a55f5ff61505ee18e144aa5fa786fc5edc6a1 verde
- afrouxamento real: sim. A guarda da limpeza deixa de segurar o commit local que está inteiro num commit do servidor. Perdem-se a mensagem, o autor e a data dele, e o nome da branch ou tag local, com a mensagem da tag. Cabe no item 5 da decisão do dono de 2026-12-30 15:24, porque o conteúdo está no servidor. A parte que não cabia, a do clone raso (A4), foi corrigida.

## Gatilhos
Gatilhos: controles do Forge, remoção de dados locais

## Achados

## Sondas
- S1 · v1 e v2 enviados, reversão para v1 só na cópia (teste do autor, os três modos) · espera: fica · obtido: fica; no head e2026ff39 saía
- S2 · arquivo apagado, recriado e enviado, apagado de novo só na cópia (teste do autor, os três modos) · espera: fica · obtido: fica; no head e2026ff39 saía
- S3 · a2 e b2 enviados, commit local volta só um arquivo para a1 (teste do autor, os três modos) · espera: fica · obtido: fica; no head e2026ff39 saía
- S4 · clone inteiro: `a.md` criado e apagado no servidor, trazido de volta só na cópia, `--seco` nos três modos, no head e2da4c37c · espera: fica · obtido: fica
- S5 · o mesmo da S4 em clone de `git clone --depth 1`, com outra branch do servidor anterior ao apagamento (agora teste do autor, os três modos) · espera: fica · obtido: fica no head 965a55f5f; no e2da4c37c saía
- S6 · a S5 na base 38a4e64fb e no e2da4c37c com a correção do A4 · espera: fica · obtido: fica nos dois, nos três modos
- S7 · `test_ambiente_git.LeituraEstatica` · espera: verde · obtido: verde no head 965a55f5f; no e2da4c37c, 1 falha
- S8 · clone raso completado depois com `fetch --unshallow`, e o `a.md` da S5 trazido de volta, ensaio e `limpar` · espera: fica · obtido: fica nos dois, por commit fora da origem
- S9 · worktree ligada a um principal raso, com o `a.md` trazido de volta nela, `limpar` · espera: fica · obtido: fica, por commit fora da origem
- S10 · clone raso com tudo enviado e mais uma coisa só dele: stash, outra branch, commit só no reflog, ignorado ou link, ensaio e `limpar` · espera: fica · obtido: fica nos cinco casos
- S11 · clone raso com o parecer já levado ao servidor por cherry-pick, ensaio e `limpar` · espera: fica, sem perda · obtido: fica, por commit fora da origem

## Primeira rodada (e2026ff39)
Reprovado com três bloqueantes:
- **A1:** a conta do servidor incluía o histórico que a cópia já tinha, e a reversão feita só nela, nunca enviada, saía (S1 a S3).
- **A2:** o ensaio renovava a hora de objetos da cópia, e um teste da suíte falhava.
- **A3:** faltavam mutantes para os operandos `rede` e `lido`, e a catraca acusava `R-QA`.

Conferido ali e ainda válido: seguram a cópia o servidor que responde sem a branch nova, o origin de outro repositório, o link com o mesmo texto de um arquivo comum e, por leitura, o submódulo (gitlink no índice e pasta `modules`). No `--entregues` não há pergunta ao servidor e o commit local segura.

## Segunda rodada (e2da4c37c)
Reprovado com dois bloqueantes; o A1, o A2 e o A3 fecharam ali.
- **A4:** no clone raso o histórico local está cortado, e a conta de repetidas não via a primeira vez. O arquivo apagado no servidor e trazido de volta só na cópia saía (S5).
- **A5:** o repositório servidor criado num teste mudado não recebia `remoto_sem_manutencao`, e a leitura estática falhava no CI (S7).

O que a regra solta e cabe na decisão, conferido ali e sem mudança desde então:
- **Dois commits locais, cada um inteiro numa branch diferente do servidor:** saem. A soma dos dois não existe pronta lá, mas cada conteúdo existe.
- **Reversão ou transporte igual ao de outra branch:** se alguém já fez no servidor a mesma mudança, com o mesmo antes e depois, o commit local sai. É o mesmo caso do parecer levado por cherry-pick.
- **Tag anotada num commit já enviado:** já saía na base.

O que segura, no clone com histórico inteiro cujo commit já foi levado: stash, outra branch com arquivo só dela, commit só no reflog, arquivo ignorado, nota do git e junção feita só na cópia.

## Terceira rodada (965a55f5f)
Delta lido inteiro: um commit, cinco arquivos. A regra nova são duas linhas no `bin/forge-copia`; o resto é texto, teste e mutante.

### Estado dos achados anteriores
- **A4 fechado.** `mesmo_conteudo` pergunta ao git se o repositório é raso e só segue com a resposta exata de que não é (`bin/forge-copia:1775`); raso, erro e resposta estranha seguram. A pergunta vem depois da conta dos commits fora do servidor, então o clone raso com tudo enviado continua saindo, e há teste disso. A S5 virou teste nos três modos, e as duas metades da condição têm mutante declarado, provado no CI. O texto do topo do arquivo e o fragmento do changelog dizem a exceção.
- **A5 fechado.** `remoto_sem_manutencao(nu)` vem logo depois do clone (`tests/test_forge_copia.py:752`). O que o teste exige não mudou: a cópia tem de ficar.

### O conserto trouxe defeito novo?
Não achei.
- **Os dois chamadores passam pela condição:** a consulta ao servidor e o `--enviadas`, por leitura.
- **O git da sombra, usado no `--apagar`, também vê o corte:** o arquivo `shallow` está entre os dados que a sombra liga (`bin/forge-copia:2637`), por leitura.
- **O clone raso completado depois** responde que não é raso, mas aí a primeira vez está no histórico e a conta das repetidas segura (S8).
- **Custo:** o clone raso cujo commit já foi levado ao servidor passa a ficar (S11). É a direção segura, e o corpo do PR diz.

## Riscos aceitos e ferramentas
Nenhum risco aceito por este parecer. Sondas só em repositórios temporários, com `gh` falso; nenhuma cópia de verdade foi apagada nem ensaiada. Testes rodados à mão no head: o módulo novo e a classe da leitura estática, 40 testes verdes. O teste mudado do A5, a suíte inteira e os mutantes: CI do mesmo head.
