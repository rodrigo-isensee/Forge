---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-atualizar-tolera-correcao
commit: bbf18e450d7f9b754a7f1167152fd2232b93892a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 · atualizar tolera uma versão de correção (E14.1229, PR 1125)

- ci: bbf18e450d7f9b754a7f1167152fd2232b93892a verde (CI run 46770089941 success; `gh pr checks 1125` lido no head b66b4185, que só acrescenta o parecer de QA, com os jobs ainda pendentes)
- escopo: diff contra a develop (base bac0f029), 1ª rodada; código revisado: `bin/forge-check`, `bin/forge-testes`, os dois testes e o mutante

## Gatilhos
Gatilhos: controle do Forge (guarda de versão do `bin/forge-check` nos projetos, que bloqueia `pr`, `entrega` e `brief gerar|selar|mensagem`), afrouxamento de regra (título do PR traz `[afrouxa-regra: ...]`, ordem do dono de 01/12, item 22)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

1. **Cópia velha com defeito de segurança já corrigido.** `bin/forge-check:11826-11827` passa a devolver `correcao` (aviso, a conferência segue) quando a cópia está exatamente uma versão de correção abaixo da `ultima` do cache, no mesmo X.Y. Se essa versão de correção fechou uma brecha num portão, a cópia antiga continua conferindo `pr`, `entrega` e `brief` até a pessoa atualizar, e cada execução mostra o aviso com o comando (`bin/forge-check:11852-11853`). Esse é exatamente o comportamento que o dono pediu (01/12, item 22), e o PR traz a marca de afrouxamento no título. O alcance é pequeno por três motivos. A janela vale só para uma versão de correção: a segunda versão de correção, ou qualquer menor ou maior diferente, volta a bloquear. Os hooks da mesma cópia já rodam desatualizados com ou sem esta guarda, que só segura o veredito de três subcomandos. E o cache `.forge/run/versao-nova` está protegido contra escrita de papel (`hooks/conformidade.json:39`, `quem: []`), então nenhum agente fabrica a defasagem de uma correção para entrar na tolerância. Isso entra como risco que o dono decidiu, não como achado (ver abaixo).
2. **Forma malformada ou manipulada.** `versao_em_tupla` (`bin/forge-check:11688`) não mudou. Sonda local do `comparar_com_o_cache_do_projeto` no head: `0.20.04`, `00.20.4`, `v0.20.4`, espaço ou quebra de linha ao redor e dígito Unicode (`0.20.٤`) caem todos na mesma tupla `(0,20,4)`, então a forma não muda a decisão. Sufixo (`0.20.4-rc1`), quatro partes (`0.20.4.1`), número, lista, `null` e caractere de controle (`0.20.4\x1b[2K`) viram `erro`, como já acontecia na base. A conta `ultima[2] - atual[2] == 1` só roda depois de `minha >= ultima` ter falhado e com `atual == minha`, então diferença negativa ou zero não chega nela. A virada `0.20.9` para `0.21.0` cai em `atrasada`, que continua bloqueando. Cache forjado: um papel não escreve o cache. Quem conseguisse escrever já tinha antes um caminho mais forte (`defasado: false` dá `ok`), e a tolerância não acrescenta nada a isso.
3. **O resto segue em falha fechada.** Duas correções abaixo, menor diferente e maior diferente continuam em `atrasada` (`bin/forge-check:11828`), que vira `bloqueio` nos projetos. A recusa agora também diz qual é a tolerância (`bin/forge-check:11856`), sem afrouxar nada. O ramo do Forge (`comparar_com_o_forge`) não produz `correcao` e ficou igual. O teste novo `tests/test_atualizar_tolera_correcao.py` cobre igual, uma abaixo, duas abaixo e menor ou maior diferente nos três subcomandos que bloqueiam; rodei aqui: 4 testes OK. Fora do delta e sem mudança: `erro` (cache ilegível ou malformado) continua só avisando, por desenho da guarda ("só bloqueia com prova positiva de atraso", docstring de `avaliar_versao`).

## Riscos aceitos e ferramentas
Risco decidido pelo dono (ordem de 01/12, item 22; o PR traz `[afrouxa-regra]` no título): enquanto a pessoa não atualiza, uma cópia uma versão de correção atrás confere `pr`, `entrega` e `brief` só com aviso, mesmo quando essa versão de correção trouxe uma correção de segurança. Como o PR só cumpre a decisão já tomada, não é preciso um aceite novo em `docs/security/aceites/`. Sugestão para outro cartão, fora deste PR: marcar na release a versão de correção que corrige segurança, para que a tolerância não valha para ela.
Ferramentas: só leitura do diff, sonda local em Python isolado (`-I`) sobre a função e o teste novo. Não usei varredura de segredos nem de dependências, porque o diff não toca dependência nem configuração com credencial.
