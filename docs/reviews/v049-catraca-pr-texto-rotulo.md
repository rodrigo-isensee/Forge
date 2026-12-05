---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-pr-texto-rotulo
commit: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: catraca pr-texto cruza `Rótulo: sem afrouxamento` com os arquivos protegidos (CATRACA-PR-TEXTO-ROTULO-VS-ARQUIVOS, E1.596)

Escopo: `git diff ce25daf5...1d0e1b1e` (`tests/catraca.py`, `tests/test_catraca.py`, `tests/mutantes/v049-catraca-pr-texto-rotulo.json`, `changelog.d/v049-catraca-pr-texto-rotulo.md`), PR 1263. Revisor diferente do autor (`R-REVIEW`). Review por leitura; rodei só a classe nova (`RotuloDeclaradoNoTextoDoPr`, 9 testes, OK), sem suíte nem mutação local.

- ci: 1d0e1b1e24ad360627ea62e56d54fe15cba7928a verde

## Achados
- A1 (bloqueante) tests/catraca.py:2288 · Com a linha do modelo do PR (`Rótulo: sem afrouxamento real (catraca)`) e só arquivo protegido no diff, o passo de regras dá espera (rc 3, amarelo); o pr-texto novo dá rc 1 e a conferência fica vermelha até o rótulo. Fere a ordem do dono de 27/11 15:42 (vermelho só por defeito).
- A2 (bloqueante) bin/forge-check:11877 · Efeito do A1: `catraca (conferência)` vermelho não está em `FORA_DA_ENTREGA` nem em `CHECKS_FORA_DA_LINHA_DO_CI`; a entrega (G3-ENTREGA-PELO-CI) e a linha `- ci:` dos pareceres não fecham, e o rótulo só vem depois do último push (os pareceres). Todo PR de arquivo protegido trava.

## Sondas
- S1 · `--modo pr-texto`, corpo com a linha do modelo (`sem afrouxamento real (catraca)`), catraca.yml mudado, evento sem rótulo · espera: não vermelho (regras já dá espera) · obtido: rc 1 (test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo, rotulos=(), rodado OK)

## Parecer
**Reprovado.** O resto está em ordem: um comportamento, 37 linhas de código (dentro do H1), oito guardas mudadas com um mutante declarado cada e o teste que o mata, o fragmento de changelog e o corpo do PR com a tabela dos ataques. O defeito está no desenho, contra a decisão do dono.

**Problema (A1, A2).** O caso que o cartão quer pegar já era barrado antes deste PR. Quando o diff muda só arquivo protegido e falta o rótulo, o passo de regras devolve `ESPERA` (O1-ESPERA-PENDENTE, `tests/catraca.py:155`) e o check `catraca` fica pendente, sem deixar o merge passar. Com a marca no título é a mesma coisa. Sem a marca e com outra violação, já sai vermelho. A conferência nova, então, não fecha nenhum furo. O que ela muda é a cor da espera legítima: o amarelo vira vermelho. E isso pega justamente o PR que segue o modelo, porque `sem afrouxamento real (catraca)` é a opção do `.github/pull_request_template.md:24` para dizer "a catraca vê afrouxamento, eu declaro que não há; peço o rótulo". O próprio PR 1263 se encaixa nesse caso (`tests/catraca.py` protegido, mesma linha no corpo) e só passou agora porque o CI roda a catraca da base. Depois do merge, qualquer PR assim fica com `catraca (conferência)` vermelho. Esse check não está nas listas de exceção do `bin/forge-check`, então nem a entrega nem a linha `- ci:` dos pareceres conseguem fechar. Como o rótulo só vale se for posto depois do último push, o fluxo trava.

**Sugestão.** Reprovar só o que é defeito de texto e deixar a espera para o passo de regras. Por exemplo: a linha que diz `sem afrouxamento` sem o qualificador `(catraca)` do modelo, com arquivo protegido no diff, reprova. Essa é a contradição de fato que a ideia viu no PR 1211. A linha do modelo, com o qualificador, segue a espera amarela. A alternativa é levar a conferência para dentro da espera (rc 3), nunca para o rc 1. Qualquer das duas pede revisar os testes `test_catraca_yml_com_a_linha_e_sem_rotulo_barra` e `test_modo_pr_texto_reprova_o_ataque_e_passa_com_o_rotulo`, além dos mutantes RD-M7 e RD-M8.

**Conferido sem achado.** A leitura do evento falha fechada (evento ilegível, sem o PR ou com rótulo malformado conta como nenhum rótulo). O nome do rótulo é comparado exato. O comentário HTML e o placeholder do modelo ficam fora. O `DIA_A_DIA` segue com o parecer de segurança (decisão do dono de 30/11). Fora do Actions, só aviso. O CI do head está verde, fora `bateria` e `catraca`, que esperam parecer e rótulo.
