---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-desfazer-git-protegido
commit: 1e90805a043fb556f6d90c4eb2f6de61742a96b3
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049, salvar e desfazer com o git protegido (PR 1826, E1.4033)

## Achados
- A1 (bloqueante) bin/forge-desfazer:71 · Com aninhado aberto e só mudança preparada e desfeita, o `forge desfazer` guarda tudo, mas sai com rc=1 e "error: No valid patches in input", sem o "Pronto" nem como recuperar. Na develop, o mesmo caso dá rc=0. Reproduzido em 3 variações.
- A2 (recomendado) bin/forge-salvar:15 · O laço lê a lista inteira de arquivos no bash, duas vezes por salvar, mesmo sem aninhado: 5 mil arquivos, de 0,3 s para 2 a 3 s; 30 mil, de 0,9 s para 11 s. Filtrar as linhas `160000` antes do laço custa menos de 0,1 s. Igual em bin/forge-desfazer:14.
- A3 (recomendado) tests/test_salvar_desfazer.py:724 · O teste do caso do A1 confere as iscas e o estado, mas não o código de saída nem a mensagem do primeiro `forge desfazer`; por isso passa com o defeito presente. Usar `self.ok(r)` e conferir o "Pronto".

## Sondas
- S1 · aninhado aberto; `a` alterado, `git add a`, `a` de volta ao original; `forge desfazer` com "sim" · espera: rc=0 e "Pronto: a pasta voltou ao último ponto salvo" · obtido: rc=1 e "error: No valid patches in input (allow with "--allow-empty")", com o material já guardado

## Parecer
Reprovado por um bloqueante (A1). O resto do diff está correto, e a correção é pequena.

- ci: 1e90805a043fb556f6d90c4eb2f6de61742a96b3 verde

**A1, em detalhe.** O `git stash push` com caminhos excluídos guarda o material e limpa a pasta, mas falha no fim quando não há diferença entre a pasta e o último registro. Nada se perde: a entrada guardada existe e a pasta fica limpa. O defeito é o comando dizer que falhou, em inglês, depois de ter feito o que prometeu. Acontece em três estados: arquivo alterado, preparado e desfeito; arquivo novo preparado e apagado; e arquivo tirado só do que está preparado. É regressão deste diff: na develop os três terminam com rc=0 e a mensagem certa. A correção precisa manter guardada a versão preparada, como o teste já exige, e não pode esconder uma falha real do guardar.

**Projeto comum, sem repositório aninhado, salva e desfaz como hoje?** Sim, no resultado. Comparei a develop (`e7d5f2d2b`) e o head em 16 situações, cada uma com 5 sequências: salvar; desfazer; guardar e recuperar; salvar e desfazer; salvar duas vezes. Olhei código de saída, mensagens, arquivos, permissões, registro, material guardado e remoto. As situações incluem nome com espaço, acento, aspas e quebra de linha, arquivo novo, apagado e renomeado, pasta que vira arquivo, arquivo ignorado, chamada de subpasta, branch protegida e projeto sem registro. Das 80 comparações, 71 são idênticas. As outras 9 são a mudança pretendida: sem nada a gravar, o salvar diz "Não há nada novo para salvar" no lugar do erro. O que muda para o projeto comum é o tempo (A2).

**A mudança visível do salvar.** É boa. O "nada novo" troca um erro que culpava uma verificação do projeto por uma frase verdadeira, sem criar branch nem registro. O aviso do aninhado sai uma vez por pasta a cada salvar, em linguagem simples, e é correto: só a troca de commit dele é salva, não o conteúdo.

**A função de 6 linhas repetida.** Aceito a repetição: são dois scripts sem biblioteca comum, e criar uma para 6 linhas custaria mais do que evita. O preço aparece no A2, que precisa ser corrigido nos dois arquivos. Um terceiro uso já justifica a biblioteca.

**O A2 não bloqueia** porque o resultado é o mesmo e nenhum requisito fixa tempo. Recomendo corrigir na mesma volta, já que a mudança é de uma linha por arquivo. Medido com o git 2.53.0, 3 voltas por tamanho, em máquina carregada: valem as proporções, não os segundos.

**Testes.** `tests/test_salvar_desfazer.py` no head revisado: 55 testes, OK. As três specs de mutação do diff e as 10 partes da suíte estão verdes no CI desse head.

**afrouxamento real: não.** Nenhuma regra, trava ou teste da fábrica sai ou enfraquece, e a catraca passou.

**Não verificado:** git diferente do 2.53.0 e aninhado ainda não registrado no projeto, que o parecer de segurança cobre.
