---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-parada
commit: 503e7170f62d2cee9c15870f2581bee48f479954
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1289 (PR 2030)

Reprovado por dois pontos de correção pequena: o desfazer ainda remove pasta de cima vazia que não é desta chamada (A1), e o CI do commit está vermelho em uma guarda da criação que ficou sem teste que a prove (A2). A parada de processos passou em todas as sondas, e o A4 do PR 2010 fechou.

Gatilhos: nenhum da lista (`R-SEGURANCA`).

Lido: o diff de `a29105be75a0744108e4e84ac9febdd40a498777` a `503e7170f62d2cee9c15870f2581bee48f479954`.

CI do commit revisado: vermelho na mutação de `tests/mutantes/v052-copia-criacao-desfaz.json`.

## Achados
- A1 (bloqueante) bin/forge-copia:476 · reproduzido: as pastas de cima saem pelo nome, sem conferir se ainda são as criadas. Refeitas vazias por outro durante a instalação, somem; com link no meio do caminho, some uma pasta vazia fora da pasta das cópias.
- A2 (bloqueante) bin/forge-copia:605 · provado no CI: sem a guarda que faz a parada esperar o git que cria o registro, o teste dela passa. O CI do commit fica vermelho e a guarda pode sair sem aviso.

## Sondas
- S1 · na instalação, apagar <cópias>/a e refazer <cópias>/a/b vazia; SIGTERM na ferramenta · espera: a/b fica · obtido: a/b apagada, no clone e na worktree
- S2 · na instalação, trocar <cópias>/a por link para uma pasta de fora que tem b vazia; SIGTERM na ferramenta · espera: a pasta b de fora fica · obtido: a pasta b de fora apagada

## Detalhe dos achados
- **A1, severidade baixa.** Esforço P. Dono: autor do `bin/forge-copia`.
  - Alcance: só pasta vazia, e só se a cópia já saiu dali por outra mão. Nenhum conteúdo se perde. Bloqueia porque o requisito da etapa é que o desfazer nunca alcance pasta de outro, e o caso nasce neste diff.
  - Causa: `self.de_cima` guarda só o caminho. O destino e o registro já são conferidos pelo descritor aberto; as pastas de cima, não.
  - Correção mínima: em `bin/forge-copia:440`, guardar `(pasta, os.open(pasta, SEM_LINK))`; em `bin/forge-copia:476`, só chamar o `os.rmdir` se `mesma(pasta, ".", fd)`. Falta o teste dos dois casos.
  - A correção foi ensaiada fora do repositório: S1 e S2 passam, e os quatro testes de `SobrasDaCriacao` seguem verdes. Resta o instante entre a conferência e o `rmdir`, que só alcança pasta vazia.
- **A2, severidade baixa.** Esforço P. Dono: autor.
  - A guarda está no código e funciona; o que se perdeu foi a prova dela.
  - Causa provável, por leitura: antes a parada forçava o git de imediato, e o registro ficava pela metade. Agora ela pede a saída primeiro, e o git limpa o que criou antes do prazo. O teste solta o git em 0,3 s, dentro do prazo de 3 s.
  - Correção sugerida, não ensaiada: em `tests/test_copia_criacao_desfaz.py:225`, segurar o git por mais que `PRAZO_PARAR_S` antes de soltar. A confirmação é a mutação verde no CI.

## Respostas às perguntas
1. **O A4 do PR 2010 fechou?** Sim. O registro só sai se ainda é a pasta aberta na criação (`bin/forge-copia:472`). O nome tomado por outra worktree fica (`test_o_registro_que_outra_worktree_tomou_fica`); trocado por link, ficam o link e o alvo.
2. **Processo de outro?** Não alcança. O filho já recolhido não recebe sinal, em sessão própria ou não. O vizinho no mesmo grupo da ferramenta segue vivo, com e sem terminal.
3. **Destino ou pasta de cima trocados por link?** O conteúdo do alvo fica em todos os casos. Só a pasta vazia do A1 sai.
4. **O `post-checkout` em sessão própria perde proteção?** Não. Com terminal, ele deixa de abrir o terminal de controle e segue com a entrada padrão. O efeito é o que o PR declara, e a parada passa a alcançar o que ele abriu.

## Há afrouxamento real de controle?
**afrouxamento real: não.** Nenhuma recusa saiu e nenhuma regra protegida mudou. Risco: até a correção do A2, a guarda da criação do registro pode ser retirada sem que um teste acuse.

## Provas
- `tests.test_copia_parada`, 19 testes: a primeira rodada, em paralelo com outros comandos, teve uma falha e um erro; a segunda, inteira, deu `OK`, e o caso que falhou passou em mais seis repetições. A causa não foi provada; no CI, a mutação que usa este arquivo está verde.
- Sondas próprias em repositórios e processos fictícios: cinco de pastas e registro, quatro de processos e terminal.
- Suíte e mutação: só no CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, as sondas e o teste do diff.
