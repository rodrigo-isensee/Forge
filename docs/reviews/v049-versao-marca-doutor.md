---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-marca-doutor
commit: 42b332d4940667d2960f6d6b1151ebb4a1ab0850
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-22
---
# Review: v049 (PR 1656, PR-1b2, E1.3328)

Diff revisado: `fcc789a27..42b332d49` (Base-sha do brief até o head), 3 commits. Código só em `hooks/doutor.py` (19 linhas novas, 3 tiradas, dentro do H1); o resto é teste, 2 specs de mutantes (11) e o fragmento.

**Correção do veredito, no mesmo head:** publiquei este parecer como aprovado e errei. Tratei como risco residual a divergência entre as duas consultas, que o desenho (seção 4) e o V1.1d (c) proíbem. A segurança achou o defeito; eu o reproduzi e reprovo.

## Achados
- A1 (recomendado) hooks/doutor.py:105 · o PR diz que a exceção da consulta da marca vai ao `erros.log`, mas nenhum teste confere: tirei a linha `hook.registrar_erro(falha)` numa cópia e os 11 testes `patch_sem_guarda` seguiram verdes. Basta afirmar `self.hook.erros` no caso que levanta.
- A2 (recomendado) hooks/doutor.py:107 · o motivo `erro` da segunda consulta se perde: `false` por tempo esgotado e `false` por falta de marca ficam iguais no registro e no log. Guardar o motivo antes do PR-1e2 deixa medir quantas vezes a rede lenta tira a tolerância.
- A3 (bloqueante) hooks/doutor.py:132 · V1.1d (c): a `ultima` gravada e a marca vêm de dois `ls-remote`; se a tag sem marca só aparece no 1.º, o registro guarda essa `ultima` com `patch_sem_guarda: true` (S1). O campo tem de dar `false` quando a `ultima` das duas consultas difere.

## Sondas
- S1 · 1.ª saída: v0.50.1 e v0.50.2 com marca, v0.50.3 sem; 2.ª saída: a mesma sem a v0.50.3; atual 0.50.0 · espera: ultima 0.50.3 com patch_sem_guarda false · obtido: ultima 0.50.3 com patch_sem_guarda true

## Os 3 s divididos entre as duas consultas
Aceito a divisão do tempo. O A3 é outro ponto: a comparação entre as respostas, não o limite.

- **O orçamento pede isso.** O Stop tem 10 s (`hooks/hooks.json`). Com 3 s para cada consulta e mais 3 s do relógio, só a rede chegaria a 9 s, sem contar o diagnóstico do dia. Estourar o limite mata o hook e pode comer o aviso de versão. Dividindo, a rede fica em 6 s no pior caso.
- **O tempo esgotado cai para o lado seguro.** Ele grava `false`, que é a regra de hoje: sem a marca, o futuro leitor não dá tolerância. O preço é perder uma comodidade por um dia. Hoje ninguém lê o campo.
- **A folga é boa em rede normal.** Um `git ls-remote` das tags do Forge levou de 0,49 s a 0,72 s em 6 medidas nesta máquina, então as duas somam perto de 1,3 s.
- **Onde quebra.** Rodei o doutor com um `git` falso que demora um tempo fixo por consulta: 0,6 s e 1,3 s gravam `true`; 1,7 s e 2,8 s gravam `false`, com o aviso de versão saindo e o total em cerca de 3 s; com 4 s a primeira consulta falha e o dia não fica marcado. O limite prático é de 1,5 s por consulta.
- **Correção do A3 e este preço.** A correção mínima é comparar as duas `ultima`. Um só `ls-remote` que devolva a `ultima` e a marca resolve o A3 e também acaba com o preço. As duas saídas mexem em `bin/forge_versoes.py`, que o PR deixou fora do corte; a escolha é do autor, dentro do H1.

## Parecer
Reprovado pelo A3. Na volta: a correção, um teste com a S1 e um mutante que tire a comparação. O impacto hoje é nenhum, porque ninguém lê o campo; bloqueia por ser requisito escrito com defeito provado, e o campo passa a decidir no PR-1e2.

O resto do corte PR-1b2 está cumprido:

- **Só no registro novo do dia:** o campo entra no dicionário novo; com `data` de hoje, o registro é regravado como estava, inclusive ao marcar `avisado` e quando outra sessão gravou primeiro.
- **V1.1f, sem herança:** a gravação de `falhou_em` escreve `false` por cima do valor antigo, e a consulta desligada só preserva `defasado` e `ultima`.
- **Falha fechada na segunda consulta:** só `(True, None)` vira `true`; estado diferente de `defasada`, erro, exceção ou resposta fora da forma dão `false`. Limite zero ou negativo, quando a primeira consulta gasta tudo, também dá `false`, sem exceção (executado).
- **Rede fora da trava:** as duas consultas rodam antes da segunda trava, e o teste afirma isso.
- **Leitores atuais sem mudança:** o `forge-check` lê `defasado`, `atual`, `ultima` e `consulta`; nenhum uso de `patch_sem_guarda` fora do doutor e da função em `bin/forge_versoes.py`.

Regras "leitura" do `docs/engineering/praticas.md`: nomes, tamanho e duplicação ok (função nova de 10 linhas, um propósito); o PR traz critério de reversão. Segurança fica com o parecer do `security-engineer` (R-SEGURANCA).

Regras "ferramenta", citadas do CI do head: suíte nas 10 partes, mutação das 2 specs do diff, catraca (conferência) e instalação verdes. À mão, só o que o diff toca: `python3 -m unittest tests.test_doutor`, 160 testes OK; `tests.test_doutor_relogio` e `tests.test_doutor_custo`, 31 OK.

- ci: 42b332d4940667d2960f6d6b1151ebb4a1ab0850 verde
`gh pr checks 1656` lido nesse head (run 51050856023, concluído com `success`): todos verdes, fora `bateria (espera parecer)`, que espera o parecer.
