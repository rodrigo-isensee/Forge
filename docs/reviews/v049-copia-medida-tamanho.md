---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-copia-medida-tamanho
commit: cc6bd2dce618d7869207d73824cebec972dbdec8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049, PR 1502 (COPIA-LEVE-DISCO, medida da cópia), E1.2306

Head da junção cc6bd2dc (merge da develop 36263f33 sem mudança de código). Diff contra a base: bin/forge_disco.py (+43), tests/test_forge_disco_tamanho.py (13 testes), duas specs de mutantes, fragmento changelog.d. Revisor: instância diferente da autora.

## Achados
- A1 (recomendado) tests/test_forge_disco_tamanho.py:98 · Falta o teste do PermissionError no stat da entrada (bin/forge_disco.py:51): trocar o except dela por OSError passa a suíte do item (sonda local), e a subcontagem ficaria silenciosa; testar o ramo de falha do stat, não só o do scandir.
- A2 (recomendado) bin/forge_disco.py:31 · O rascunho dizia "arquivos regulares", mas o ataque 6 dele pede paridade com o du; a função soma blocos de pastas e do inode do atalho, como o du. Correto pelo oráculo; registrar a leitura no desenho copia-leve-disco.md para o C7 não medir outra coisa.

## Sondas

## Parecer
Aprovado no cc6bd2dc, só no que a E1.2306 pede.

- tamanho_da_copia (bin/forge_disco.py:31-60): soma st_blocks*512 de cada entrada com stat sem seguir atalho (follow_symlinks=False), conjunto (st_dev, st_ino) para contar cada inode uma vez (hardlink e laço), só desce em pasta real, então atalho para fora, para o pai e os objetos emprestados por objects/info/alternates ficam fora. Erro: raiz ausente, arquivo no lugar da pasta e permissão negada sobem como OSError com o caminho; só FileNotFoundError de entrada sumida na varredura é ignorado. Bate com o rascunho (6 ataques, um teste por classe; ataque 6 confere contra o du -sk com ±1 bloco).
- D0 de 14/12 13:00: FOLGA_COPIA_MB = 10 (bin/forge_disco.py:13) e cabe_na_meta(ocupado, arvore) aceita até arvore + 10 MiB, com o limite exato testado (igual cabe, 1 byte a mais não). LIMITE_COPIA_MB saiu (teste de ausência por hasattr). O docstring registra que a D0 mede pelo delta do df e esta função conta como o du; sem chamador ainda, conforme o escopo (não liga ao forge-copia).
- O número mora só em bin/forge_disco.py: git grep de FOLGA_COPIA_MB, LIMITE_COPIA_MB e cabe_na_meta acha só ele, o teste que fixa o valor, a spec de mutantes e o fragmento changelog.d.
- Guardas do diff: uma linha de mutante por guarda nas duas specs (até 8 por arquivo); forge-mutante --processos 1 nas duas specs no cc6bd2dc: os 12 morreram; --cobertura --base 36263f33: as guardas de bin/forge_disco.py:40, 45, 54, 58 e 66 cobertas por mutante declarado.
- Testes do item: python3 -m unittest tests.test_forge_disco_tamanho, ambiente limpo: 13 testes OK. Subprocesso (git, du) com ambiente limpo e sem shell.
- Tamanho: 43 linhas de código em bin/, dentro do H1; um comportamento.

- ci: cc6bd2dce618d7869207d73824cebec972dbdec8 verde
gh pr checks 1502: suíte 1/10 a 10/10, mutação das duas specs, instalação 3.14, catraca, bateria (verificações longas, passos, 3.14) em pass; só bateria (espera parecer) pendente.
