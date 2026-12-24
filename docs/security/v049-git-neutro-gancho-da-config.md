---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-git-neutro-gancho-da-config
commit: 7653600c4856331b24c0364ba9db0afea627c657
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 (E1.3831, PR 1725)

Gatilhos: arquivo de controle do Forge (`bin/forge-check`), execução de programa vindo da configuração da cópia lida.

afrouxamento real: não. As conferências mudadas recusam mais do que antes, e nenhuma regra, guarda ou teste existente sai. O rótulo é pedido pela catraca porque o PR muda arquivo protegido e traz um teste que pode ser pulado conforme a versão do git.

O desenho da correção está certo, e nenhum achado mostra regressão de proteção. O veredito é reprovado porque duas guardas da suíte falham por causa deste PR.

## Achados
- A1 (bloqueante) bin/forge-check:13352 · a guarda da saída sanitizada reprova: a mensagem interpola `quais`, nome da lista de caminhos que ela vigia. O valor já sai de `caminho_impresso`, sem vazamento; troque o nome da variável ou sanitize na própria mensagem, sem criar exceção no teste (S1).
- A2 (bloqueante) tests/test_git_neutro.py:287 · a guarda do ponto único do git nos testes reprova: `versao_do_git` roda o git sem o `env=` de `ambiente_git`. Passe o ambiente do ponto único, sem isenção (S2).
- A3 (recomendado) changelog.d/v049-git-neutro-gancho-da-config.md:4 · a frase sobre as demais leituras do git é mais ampla do que a mudança: restrinja-a às leituras que este PR altera.

## Sondas
- S1 · python3 -m unittest tests.test_forge.SaidaSanitizada · espera: OK · obtido: FAILED (failures=1), 13352 em test_todo_valor_de_caminho_numa_fstring_passa_pelo_sanitizador
- S2 · python3 -m unittest tests.test_ambiente_git.LeituraEstatica · espera: OK · obtido: FAILED (failures=1), test_git_neutro.py:287 em test_nenhum_modulo_roda_git_sem_o_ponto_unico

## Detalhe dos achados
A1 e A2: sem caminho de ataque; são guardas vermelhas, reproduzidas aqui e no CI (partes 3 e 6 da suíte, run 51585437163). Esforço P. Dono: autor do PR.

A3: severidade informativa, esforço P, dono: autor do PR. O texto público de segurança diz só o que o código faz.

Conferido no head:
- Gancho da configuração (`bin/forge-check:653`, `:668`): o evento entra na lista zerada, com nome acentuado, com `=`, fora do UTF-8 e vindo de `include`; configuração ilegível não roda o comando. O `fetch` passou a ler a lista antes de rodar.
- Submódulo (`bin/forge-check:12167`, `:12190`, `:13350`; `bin/forge_patch.py:82`): o que deixou de ser aberto vira recusa, e índice ilegível também. A troca de commit segue à vista. No `docs`, vira aviso, e o resultado do modo estrito não muda.
- `diff` entre commits (`bin/forge-check:650`): só a troca de commit do submódulo aparece.
- `bin/forge_patch.py:56`: usa o `git()` do `forge-check`; o tempo esgotado vira recusa.

Teste que pode ser pulado (`tests/test_git_neutro.py:362`): prova o que diz. O git comum roda a isca, com o `core.hooksPath` neutralizado, e o do Forge não a roda. No CI o git é 2.56.1, e a parte 7 da suíte, que inclui o módulo, terminou verde com 0 pulados: o caso foi exercitado. O log do CI não traz uma linha por teste; a prova a citar é a contagem de pulados da parte, não a linha com `ok` que o corpo do PR pede.

Provas: `tests.test_git_neutro` local, 41 testes, OK, 1 pulado (git 2.53). No CI do head, a mutação das quatro specs está verde, e a suíte, vermelha nas partes 3 e 6 (A1 e A2).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática e testes locais em repositório descartável.
