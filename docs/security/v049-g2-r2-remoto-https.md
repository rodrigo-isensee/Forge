---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-g2-r2-remoto-https
commit: a794148fbf55c438035c2649071e787a8d99d0e3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-04
---
# Review de segurança: v049 (PR 1202, R2 do G2: origin só https e ssh)

E1.316, 1.ª rodada sobre `ba53eebf..a794148f`: `bin/forge_pareceres.py:18` (o `REMOTO` troca `https?` por `https`), `tests/test_forge_pareceres.py:302-303` (dois casos `http://` no `test_c23`), `tests/mutantes/v049-g2-r2-remoto-https.json` (M1, novo) e o fragmento de `changelog.d/`. Nenhum hook, workflow, `tests/config.json` nem `hooks/conformidade.json` tocado.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, arquivo protegido; mitigação M18.1 A1 do G2)

## Conclusão
- **Afrouxa: não.** O delta só tira uma forma aceita do `origin`; tudo o que casava antes e segue casando é `https://`, `ssh://` ou `usuario@host:`, e o `http://` passa a recusar (fail-closed) em todos os usos de `repositorio_do_remoto` (`bin/forge_pareceres.py:55`, `:154`, `:168`, `:219`, `:278`).
- **Pergunta fixa do G2 (quem grava ou faz contar um `aprovado`, e por onde).** Gravar: quem tem token com escrita de status no repositório, pelo `gh api POST statuses` (`bin/forge_pareceres.py:159-161`), sem mudança aqui. Contar: só o status mais novo do contexto cujo `creator` é a conta dona do repositório do `origin` (M1.4, `:52-55`), com a descrição do `publicar` (`:172`), no head do PR aberto do mesmo repositório (M18.1, `:153-154`). O delta fecha o caminho em que um `origin` em `http://` (escrito na config ou produzido por `url.<base>.insteadOf`, que o `git remote get-url` aplica) fornecia o host e o dono usados como conta aceita: agora recusa antes de qualquer leitura. Nenhum caminho novo para gravar ou contar.
- **Sondas de borda (regex no head):** `http://github.com/d/r.git`, `http://u:p@github.com/d/r`, `http:github.com/d/r`, `git+http://github.com/d/r`, `http//x@github.com:d/r` e `HTTPS://...` não casam; `https://`, `ssh://git@` e `git@host:` seguem casando. A segunda alternativa (`[^@/:]+@`) não reabre o `http://`, pois o `:` e a `/` do esquema ficam fora da classe. Com `-c url."http://evil.example/".insteadOf=https://github.com/`, o `git remote get-url origin` devolve `http://evil.example/d/r.git`, que agora recusa.
- **Teste e mutante:** `python3 -m unittest tests.test_forge_pareceres.RemotoDoPr` verde (5 testes); M1 aplicado à mão (`https` volta a `https?`): o `test_c23` falha nos dois subtestes `http://` (failures=2); restaurado, árvore limpa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática do delta e sondas locais da regex e do `git remote get-url`. Varredores de segredo, de workflow e SAST ausentes do PATH: lacuna registrada, sem efeito num delta de uma linha de regex sem segredo.
