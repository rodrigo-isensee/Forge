---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-publicar-recusa-veredito-trocado
commit: e00b2d345c6189eddb9ff766ef2984101b9d64fe
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049 (E1.4216, PR 1890, código da E1.4197)

- ci: e00b2d345c6189eddb9ff766ef2984101b9d64fe verde

Base 28756934 (Base-sha do brief). Diff lido inteiro, quatro arquivos: `bin/forge_pareceres.py`, `tests/test_forge_pareceres.py`, `tests/mutantes/v049-publicar-veredito.json` e o fragmento de `changelog.d/`. No CI do head, os checks estão concluídos e verdes, inclusive as dez partes da suíte e a mutação da spec do diff; esperam só `bateria (espera parecer)` e `catraca (espera rótulo)`.

## Achados
- A1 (recomendado) tests/mutantes/v049-publicar-veredito.json:87 · a spec tem 9 mutantes; a regra das guardas do diff (agents/tech-lead.md:27) manda abrir a `-2.json` quando passa de 8.
- A2 (recomendado) docs/adr/0019-parecer-como-status.md:30 · a ADR lista o que o `publicar` confere antes de gravar e não cita a recusa nova (aprovar o commit que o mesmo papel já reprovou na branch). Uma frase nesse item basta.

## Parecer
Aprovado. O PR faz o que a E1.4197 pede, num comportamento só, com 27 linhas somadas em `bin/`.

- **Reprovado para aprovado:** recusado antes do comentário, sem comentário, status nem registro gravado (`bin/forge_pareceres.py:550`, dentro do `try`, com `já gravado: nada`). Olha todas as versões e todas as páginas, então um aprovado mais novo não esconde o reprovado antigo.
- **Aprovado para reprovado:** aceito. A condição da linha 550 deixa o reprovado fora da leitura, e o caminho dele é o mesmo da `develop`. O status do papel passa a falha, o agregado a `pending`, e o commit não volta a aprovado.
- **Leitura de status que falha:** aprovar é recusado (erro do `gh` ou resposta fora da forma). O reprovado grava o comentário e o status em falha; o erro só aparece depois, no cálculo do agregado, que já era assim, e o comando sai com rc 1 dizendo o que ficou gravado.
- **Outro papel:** não conta, porque o contexto do status é o do papel.
- **Outra branch no mesmo commit:** não conta só quando o comentário íntegro (sha256 da descrição) prova a outra branch. Sem prova (comentário editado, sem `branch:`, sem `target_url`), conta como a mesma e recusa. Se o comentário foi apagado, a leitura falha e também recusa.
- **`riscos-aceitos`:** segue a regra do aprovado nos dois sentidos: não sai depois de um reprovado, e o reprovado sai depois dele.
- **Mensagem da recusa:** nomeia o commit, o papel, o veredito anterior com o link e o caminho certo (commit novo, com a nova revisão publicada nele). O caminho é provado por `test_commit_novo_muda_o_veredito`.
- **Teste antigo:** voltou à forma da `develop`. A primeira versão do PR mudava uma linha dele; o diff atual do arquivo de testes não remove nem altera linha nenhuma, só soma.
- **Corpo do PR:** bate com o código, inclusive nos limites declarados (a conferência da entrega segue recusando os dois sentidos; não há trava entre a leitura e a gravação). Traz medida e critério de reversão.

afrouxamento real: não. Em relação à `develop`, a mudança só acrescenta uma recusa ao aprovar; o caminho do reprovado, a leitura dos pareceres e a conferência da entrega não mudam. O rótulo é pedido só porque `bin/forge_pareceres.py` é arquivo de controle.

Testes rodados aqui, um módulo por vez: `tests.test_forge_pareceres.VereditoTrocado` (14 testes, OK) e `tests.test_forge_pareceres.Comando.test_veredito_trocado_pelo_comando` (1 teste, OK). A suíte e a mutação são as do CI; não rodei mutante à mão. Nenhuma publicação real testou a recusa: a prova é com o `gh` falso.
