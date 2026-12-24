---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-pareceres-envio-unico
commit: 8e3eb740d17ef51ee89d6dbdf798a481357f9a1b
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v052, PR 1732 (E900.14, parecer da E900.21)

Gatilhos: controles do Forge (envio de parecer, `R-REVIEW` e `R-VERIFY`)

afrouxamento real: não. `bin/forge_pareceres.py`, `bin/forge-check` e os hooks não mudam, e o comando não publica, não grava status nem decide aprovação. A2 pede que o envio fique literal, para isso não depender da configuração da cópia.

## Achados
- A1 (bloqueante) bin/forge-enviar-pareceres:89 · Com arquivo no índice da raiz (`git add` sem commit), a junção é recusada no 2.º commit e o desfazer apaga esse arquivo, sem aviso. Reproduzido (S1). Recuse a raiz com mudança no índice antes de juntar, com teste.
- A2 (recomendado) bin/forge-enviar-pareceres:93 · Escreva o envio por extenso: opções antes de `--`, sem tags, e a ref completa dos dois lados (`refs/heads/<branch>:refs/heads/<branch>`), com teste. A mensagem da linha 95 usa a mesma forma.
- A3 (recomendado) bin/forge-enviar-pareceres:52 · não explorável: confira também o nome do documento (`<pedido>.md` ou o da branch, como a receita pede); hoje vale qualquer nome na pasta do papel.

## Sondas
- S1 · três cópias válidas; na raiz, `git add novo.py` sem commit; roda o comando · espera: recusa com novo.py intacto no índice · obtido: rc=1, 0 envios, `git status` vazio e novo.py apagado da pasta

## As perguntas do brief
- **Autoria do parecer:** mantida. O texto tem de ser o publicado pelo papel neste head, com a conta dona, o registro do `publicar` e o sha256 do comentário (`:75-79`).
- **Um documento por commit:** mantida. Um commit só sobre o head, um arquivo comum só, na pasta do papel (`:47-53`).
- **Um veredito por commit de código:** mantida. O status vale só se a origem é o head atual (`:78`), e parecer exigido ou publicado que falta recusa tudo (`:81-83`).
- **Conferência antes do envio:** mantida. O envio passa pelo pre-push da cópia, e o `forge-check pr` confere depois.
- **Nome de cópia vira comando?** Não. Nada passa por shell; o caminho é resolvido para absoluto e sai entre aspas nas mensagens.
- **Nome de branch vira comando?** Não chega a um shell. A2 pede a ref completa no envio.
- **Leitura da cópia do revisor:** usa a leitura do git que ignora programas da configuração da cópia. Sonda local com 23 chaves de programa e 7 ganchos plantados na cópia: nenhum rodou.
- **O envio leva mais do que os documentos?** Os commits, não: a raiz tem de estar no head do PR, e só os commits conferidos entram. A2 tira do caminho o que a configuração da raiz poderia somar.

## Provas e ferramentas
- Rodado aqui: `tests/test_pareceres_envio_unico.py` (18 testes, OK) e nove sondas locais, sem rede.
- Lidos: o diff inteiro, as funções importadas de `bin/forge_pareceres.py` e o `.githooks/pre-push`.
- Mutação e suíte: só no CI, verdes no head revisado.
- Não verificado: o uso num PR real.
- Riscos aceitos: nenhum.

## Detalhe dos achados
- A1: severidade média (perda de trabalho não commitado, sem atacante), esforço P, dono `tech-lead`.
- A2: severidade baixa, esforço P, dono `tech-lead`.
- A3: severidade informativa, esforço P, dono `tech-lead`.
- O A2 do review (duas cópias do mesmo papel) segue valendo e não se repete aqui.

- ci: 8e3eb740d17ef51ee89d6dbdf798a481357f9a1b verde
