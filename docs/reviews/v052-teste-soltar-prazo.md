---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-soltar-prazo
commit: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052-teste-soltar-prazo (PR 1768, E900.235)

## Achados
- A1 (recomendado) tests/test_jarvis_soltar.py:290 · o `p.wait(10)` não tem mensagem própria: ao estourar sai `TimeoutExpired`, a mesma forma da queda antiga. Um `self.fail` dizendo que o atalho não saiu 10 s depois do sinal faria a guarda cair por asserção e separaria as causas

## Parecer
Aprovado. O diff só toca teste, spec de mutantes e fragmento; `scripts/` não muda.

Afrouxamento real: não. Nenhuma asserção saiu, nenhum prazo subiu e o prazo de saída do atalho segue em 10 s. O teste só fixa o momento do sinal.

1. **A espera prova o mesmo que antes?** Sim. O caso é o sinal com a sessão aberta e o laço no sono; a espera garante essa situação em vez de contar com a sorte. Ela deixa de passar por acaso pela janela anterior à abertura do `claude`, que o teste nunca se propôs a cobrir e só acertava em parte das voltas. Esse comportamento do atalho é real, não foi consertado aqui, e o corpo do PR diz isso em "O que não foi verificado".
   Sonda própria com o método real do teste, classe `Forge` e `gh` falso que marca o fim, sinal até 12 ms depois da marca:
   - sem a espera: 4 presas em 120, todas com o `claude` ainda não aberto; das 25 voltas em que ele já tinha aberto, nenhuma prendeu;
   - com a espera: 0 em 120.
   No `scripts/jarvis` (classe `Projeto`), que o autor não mediu: 0 presas em 310 sem a espera e 0 em 60 com ela. A amostra não exclui uma janela rara nesse atalho.
   As 5 voltas do autor em que o laço ainda dormia depois da saída não apareceram na minha sonda; seguem sem diagnóstico, como o PR declara.
2. **Os mutantes morrem pelo motivo certo?** Sim, pela leitura. Sem o `kill` do grupo (`scripts/jarvis:225` e `scripts/jarvis-forge:184`), o `wait` seguinte espera o sono de 30 s e o atalho não sai em 10 s: é o efeito que a guarda evita. O erro basta porque o `forge-mutante` só o conta quando o mesmo teste passa sem o mutante, e a espera nova tira a outra causa conhecida do mesmo erro. A asserção final do teste já tem mutante próprio, sem o `trap`, em `tests/mutantes/v049-copia-apaga-atalho-4.json`. A forma da morte é o A1.
3. **A espera tem teto e mensagem?** Sim: 10 s em relógio monotônico e "o claude não abriu em 10 s", distinta da mensagem do laço que não nasceu.
4. **O corpo confere com o diff?** Sim: três arquivos, espera só neste teste, dois mutantes, um por atalho. O motivo de não pôr a espera no `abrir_em_grupo` confere com `LimpezaDaPasta`, que sinaliza com o `gh` falso em curso.

Rodado aqui: o teste do diff nas duas classes, verde. A mutação não rodou aqui (o `forge-mutante` recusou por CPU estrangulada no cgroup); vale o check de mutação do CI, verde no head de código.

- ci: 60e4ad413071a4aebbdfb955a3b2a5cfc808c10f verde
