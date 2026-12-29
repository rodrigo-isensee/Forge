---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.51.2
branch: melhoria/release-0.51.2
commit: 3848fcd47ddd9d77d27cee323af2fcb2f5082186
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: leva da 0.51.2 contra a main (release-0.51.2 E2.4, PR 1970)

**Aprovado, com uma recomendação não explorável.** Lido o diff de `bin/`, `hooks/`, `skills/`, dos modelos e das notas, de origin/main (fd636c0b441aa446a05435f8b190d91f3ffda7fa) até o `commit:`, mais o corpo do PR. Os 23 PRs da leva têm parecer de segurança próprio, todos aprovados; aqui se julga o conjunto.

- ci: 3848fcd47ddd9d77d27cee323af2fcb2f5082186 verde

afrouxamento real: não. Nenhuma recusa sai sem outra igual ou mais estrita no lugar. As formas de `git config` que passam a ser aceitas (#1948) são as recusadas por engano, e a revisão do PR as passou ao git sem achar gravação de chave protegida. A leitura que deixa de comparar o remoto (#1962) não grava nada. Workflows, `.githooks/`, `docs/regras/`, `hooks/conformidade.json`, `tests/config.json` e `tests/catraca.py` não mudam.

## Gatilhos
Gatilhos: hooks (`hooks/conformidade.py`, `hooks/parecer.py`), controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, `bin/forge-mutante`), etapas que apagam cópias (`bin/forge-copia`, `bin/forge-fechar`).

## Achados
- A1 (recomendado) bin/forge-copia:2731 · não explorável: o `base --desligar` não pega a trava da limpeza; a cópia que volta do `.lixo/` ao nome no meio da procura não é vista, e a base sai (reproduzido, com a volta forçada). Refazer a base recupera a cópia. Correção: procurar de novo antes de apagar, com a trava.

## Sondas

## Regras afrouxadas da versão
Nenhuma. As linhas `afrouxamento real:` de review, QA e segurança dos 23 PRs dizem "não" ou "nenhum", como o corpo afirma. Arquivos protegidos que mudam, todos sem afrouxamento:

| PR | Arquivo | Afrouxa? | Motivo |
|---|---|---|---|
| #1920 | `bin/forge_pareceres.py` | não | todo status segue exigindo o comentário relido e igual |
| #1923 | `hooks/parecer.py` | não | o atalho ganha condições; fora delas, a conferência é refeita |
| #1928 | `bin/forge-check` | não | só um commit vale como ref, e o submódulo escondido volta a contar |
| #1931 | `hooks/conformidade.py` | não | só acrescenta uma pasta protegida |
| #1948 | `hooks/conformidade.py` | não | a opção desconhecida passa a contar como gravação |
| #1950 | `bin/forge-mutante` | não | a saída muda de 1 para 2; as duas reprovam |
| #1951, #1962 | `bin/forge-check` | não | muda o texto dos briefs; nenhuma função de conferência muda |

## Como os PRs se juntam
Pela leitura do código, salvo onde digo que houve sonda.

- **Cópias (#1941, #1949, #1952, #1954):** o `limpar`, o fechamento e a limpeza geral usam os mesmos nomes no `.lixo/`. A sobra não conferida volta ao nome, e só a conferida é terminada. O fechamento não usa a trava, mas confere a identidade da pasta a cada troca de nome. O `limpar` também segura o clone com commit só no reflog, então não desfaz a guarda do #1941.
- **Cópias e base de objetos (#1961 com os outros quatro):**
  - Sonda: a sobra no `.lixo/`, conferida ou não, segura a base.
  - Sonda: a cópia que sai do nome durante a procura também a segura.
  - Sonda: a que volta ao nome durante a procura escapa; é o A1.
- **Hooks (#1923, #1931, #1948):** as três mudanças ficam em funções separadas. O atalho do parecer lê os remotos e o repositório escolhido na configuração da cópia, e a leitura nova do `git config` não os libera na mesma linha.
- **Comparação de commits e atalho (#1928, #1923):** o resultado gravado só vale para o mesmo head, a mesma base e a mesma versão da ferramenta. O resultado de antes da atualização não é aproveitado.
- **Pareceres e briefs (#1920, #1951, #1962):** o brief manda publicar antes do commit, e a publicação repetida aproveita o comentário sem status, com o mesmo texto e o mesmo commit. Gravar a entrega segue exigindo o remoto e o CI.
- **Abertura de PR (#1956):** a linha preenchida só relata o que a catraca acusou; não escreve decisão do dono nem aplica rótulo.

## Detalhe dos achados
**A1, severidade baixa, esforço P, dono: `tech-lead`.** `dependentes` lista a pasta das cópias e depois o `.lixo/`. A cópia que está no `.lixo/` na primeira leitura e volta ao nome antes da segunda não aparece em nenhuma.
- **Prova:** sonda com a volta forçada entre as duas leituras: saída 0, base apagada, `status` da cópia com erro. Depois do `base --atualizar`, `status` e `fsck` saíram 0.
- **Por que não bloqueia:** exige o `--desligar`, que o dono roda à mão fora do sandbox, no mesmo instante em que outra limpeza devolve uma cópia. O trabalho próprio da cópia fica nela. Na main, o `--desligar` apagava a base sem procurar ninguém.
- **Limite da correção:** o fechamento não usa a trava da limpeza; por isso a segunda procura, e não só a trava.

## Notas e texto público
O `CHANGELOG.md` e o corpo do PR 1970 não descrevem ponto aberto nem ensinam a contornar controle. A marca muda só versão, `CHANGELOG.md` e fragmentos.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Recomendações já abertas nos pareceres dos PRs:** #1951 (A1), #1954 (A1), #1962 (A1), todas não exploráveis. As de texto do #1962 (A2) e do #1963 (A1) estão atendidas nas notas e no corpo.
- **Segredos:** nenhuma ocorrência das formas comuns de token e de chave privada nos commits da leva.
- **Lacuna:** as ferramentas de segredos, de dependências, de análise estática e de workflow não estão no PATH.
- **Não verificado:** suíte e mutação à mão (valem as do CI), a contagem da catraca contra a main que o corpo cita (a rodada local passou de 170 s e foi cortada), limpeza em pasta real de cópias e a atualização de ponta a ponta entre as versões.
