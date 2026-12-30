---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-origin-com-e-sem-git
commit: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, endereço com e sem .git (E900.1124, PR 2009)

## Sondas

## Parecer
Aprovado, sem achados. O PR faz só o que a decisão do dono de 30/12 (I2312-2218) autoriza: "pode tratar com e sem .git como o mesmo".

- Escopo: a única mudança de comportamento está em `clone_liberado` (`hooks/conformidade.py:4940`). Os dois endereços perdem no máximo um `.git` do fim e são comparados ao pé da letra. Dono, nome, servidor, protocolo, usuário, porta, caixa e barra do fim seguem contando.
- Falha fechada: endereço ausente, ilegível, vazio ou só `.git` vira texto vazio, e o `bool(meu)` recusa. As conferências de pasta (filho direto da área, `.git` próprio) não mudaram.
- Testes: `tests/test_origin_com_e_sem_git.py` cobre as duas ordens, 21 diferenças recusadas contra as duas formas da sessão, o vazio dos dois lados e a falta de `origin`. Os casos de recusa têm controle positivo. Rodado neste head: 4 testes, OK.
- Mutantes: oito declarados em `tests/mutantes/v052-origin-com-e-sem-git.json`; `v049-e1819-3b.json` só acompanha o texto da linha, com as mesmas guardas. As duas specs passaram no CI; não foram rodadas à mão.
- Título e corpo do PR dizem o afrouxamento e citam a decisão do dono; há fragmento em `changelog.d/` e critério de reversão.
- Develop de 30/12 (`5aaf8f115f4a89cade139088033f58fe03ecf8c1`): a junção simulada não tem conflito nem arquivo em comum, e o `git patch-id --stable` é o mesmo antes e depois. Trazê-la não muda o patch.

- afrouxamento real: sim

Motivo: o registro de autoria passa a aceitar um par que antes recusava, o clone e a sessão cujos endereços diferem só no `.git` do fim. O risco que resta é um servidor em que os dois nomes sejam repositórios distintos; a decisão do dono cobre esse caso ao tratá-los como o mesmo.

- ci: 2f43dd3541375ac40edb99efd83e58a5c0f7eee7 verde
