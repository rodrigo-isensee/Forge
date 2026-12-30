---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-patchid
commit: de9c7003a8d1c7b11907dec2e270d795046676db
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, PR 1981 (E900.912, parecer da E900.921)

## Achados
- A1 (recomendado) bin/forge-fechar:1829 · No git 2.38, que passa no merge-tree e não tem `--verbatim`, a parada diz só "não consegui comparar o patch"; a causa aparece no `usage` do git, acima. Citar "git 2.39 ou mais" nesta mensagem e na da linha 1830, como a linha 1815 já faz com o 2.38.

## Parecer
Aprovado, com uma recomendação que não bloqueia. O passo 2b só reaproveita os pareceres quando o patch é igual também em espaço e recuo, inclusive nas linhas de contexto. É um comportamento só, numa linha de código e duas de comentário.

afrouxamento real: não. A comparação nova recusa casos que a antiga aceitava, e o git sem a opção para o fechamento em vez de seguir. Nenhuma guarda, teste ou mutante saiu.

### As perguntas do brief
**1. Parar com mensagem clara basta no git menor que o 2.39?** Parar basta. O passo 2b já exige o 2.38 pelo `merge-tree --write-tree`, então só o 2.38 passa a parar aqui; abaixo dele, a parada já existia. Os comandos que aceitam versão menor não usam esta função. A parada é segura: o código de erro do `patch-id` atravessa o `awk` pelo `pipefail`, e nada é enviado nem mesclado. A mensagem é compreensível, mas não diz a versão: é o A1.

**2. O comentário e a spec antiga dizem o que o código faz?** Sim. O comentário de `patch_de` diz que número de linha não conta e que espaço, recuo e contexto contam, o que a sonda abaixo confirma. Em `tests/mutantes/v049-fechar-2b-head-rotulo.json`, nenhuma guarda fala de espaço nem da opção antiga, e o trecho procurado de cada mutante aparece uma única vez no código novo. Os outros comentários que citam o patch-id (linhas 12 e 1823) seguem certos.

**3. Os testes provam a mudança?** Sim. Há o recuo no contexto, que para; o recuo longe do patch, que reaproveita; e o git sem a opção, que para. Os dois mutantes novos (voltar à opção antiga; engolir a falha do `patch-id`) cobrem a linha mudada, e a mutação está verde no CI.

### Provas
- `python3 -m unittest -q tests.test_fechar_2b_head_rotulo` na cópia de revisão: 10 testes, `OK`.
- Sonda do `git patch-id` (git 2.53.0) com o mesmo patch em variantes: só o recuo do contexto mudado, `--stable` dá o mesmo id e `--verbatim` dá outro; só o número de linha mudado, `--verbatim` dá o mesmo id. Opção desconhecida sai com 129, o código que o teste simula.
- `shellcheck bin/forge-fechar`: sem apontamento.
- Não executado: git anterior ao 2.39 de verdade, como o PR já declara.

- ci: de9c7003a8d1c7b11907dec2e270d795046676db verde
